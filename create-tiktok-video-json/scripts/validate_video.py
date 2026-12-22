#!/usr/bin/env python3
"""Validate the bundled JSON schema subset and timeline. Does not generate or inspect media."""
import argparse
import json
from pathlib import Path
import re
import sys

SUPPORTED = {'$schema', '$defs', '$ref', 'title', 'description', 'type', 'properties',
             'required', 'additionalProperties', 'items', 'minItems', 'minLength',
             'minimum', 'maximum', 'enum', 'const', 'pattern'}


def load_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('Duplicate JSON object key: ' + key)
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError('Non-JSON numeric constant: ' + value)
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=pairs,
                      parse_constant=reject_constant)


def check_schema(node):
    if set(node) - SUPPORTED:
        raise ValueError('Unsupported keyword in bundled schema: ' + str(set(node) - SUPPORTED))
    for key in ('properties', '$defs'):
        for child in node.get(key, {}).values():
            check_schema(child)
    if 'items' in node:
        check_schema(node['items'])


def structural(value, rule, root, path='$'):
    if '$ref' in rule:
        prefix = '#/$defs/'
        if not rule['$ref'].startswith(prefix):
            raise ValueError('Only bundled local definition references are supported.')
        return structural(value, root['$defs'][rule['$ref'][len(prefix):]], root, path)
    kinds = rule.get('type', [])
    kinds = [kinds] if isinstance(kinds, str) else kinds
    matches = {'null': value is None, 'object': type(value) is dict, 'array': type(value) is list,
               'string': type(value) is str, 'boolean': type(value) is bool,
               'integer': type(value) is int, 'number': type(value) in (int, float)}
    if kinds and not any(matches.get(kind, False) for kind in kinds):
        return [path + ': expected ' + '/'.join(kinds)]
    errors = []
    if 'const' in rule and value != rule['const']:
        errors.append(path + ': incorrect constant')
    if 'enum' in rule and value not in rule['enum']:
        errors.append(path + ': unsupported value')
    if type(value) is dict:
        props = rule.get('properties', {})
        errors.extend(path + ': missing field ' + key for key in rule.get('required', []) if key not in value)
        for key, child in value.items():
            if key in props:
                errors.extend(structural(child, props[key], root, path + '.' + key))
            elif rule.get('additionalProperties') is False:
                errors.append(path + ': unknown field ' + key)
    if type(value) is list:
        if len(value) < rule.get('minItems', 0):
            errors.append(path + ': too few items')
        for index, child in enumerate(value):
            errors.extend(structural(child, rule['items'], root, path + '[' + str(index) + ']'))
    if type(value) is str:
        if len(value) < rule.get('minLength', 0) or (rule.get('minLength', 0) > 0 and not value.strip()):
            errors.append(path + ': text too short')
        if 'pattern' in rule and not re.search(rule['pattern'], value):
            errors.append(path + ': invalid identifier/format')
    if type(value) in (int, float):
        if 'minimum' in rule and value < rule['minimum']:
            errors.append(path + ': below minimum')
        if 'maximum' in rule and value > rule['maximum']:
            errors.append(path + ': above maximum')
    return errors


def validate(plan, schema):
    check_schema(schema)
    errors, warnings = structural(plan, schema, schema), []
    if errors:
        return errors, warnings
    total, fps = plan['format']['duration_frames'], plan['format']['fps']
    assets = {asset['asset_id']: asset for asset in plan['assets']}
    scenes = plan['scenes']
    if len(assets) != len(plan['assets']):
        errors.append('Asset IDs must be unique.')
    if len({s['scene_id'] for s in scenes}) != len(scenes):
        errors.append('Scene IDs must be unique.')
    if scenes[0]['beat'] != 'hook' or not any(s['beat'] == 'payoff' for s in scenes):
        errors.append('Identify an opening hook and a payoff in the timeline.')
    for asset in assets.values():
        aid = asset['asset_id']
        if (asset['kind'] == 'image') != (asset['duration_frames'] is None):
            errors.append(aid + ': images need null duration; video/audio need a positive duration.')
        if asset['status'] == 'ready' and not asset['location']:
            errors.append(aid + ': ready asset needs an actual location.')
        if not asset['generation_prompt'].strip():
            errors.append(aid + ': describe generation or the supplied/licensed asset.')
        for rid in asset['reference_ids']:
            if rid not in assets:
                errors.append(aid + ': unknown reference asset ' + rid)
    visited, active = set(), set()
    def visit(aid):
        if aid in active:
            errors.append('Asset reference cycle involving ' + aid)
            return
        if aid in visited:
            return
        active.add(aid)
        for rid in assets[aid]['reference_ids']:
            if rid in assets:
                visit(rid)
        active.remove(aid)
        visited.add(aid)
    for aid in assets:
        visit(aid)
    cursor = 0
    for scene in scenes:
        sid, start, length = scene['scene_id'], scene['start_frame'], scene['duration_frames']
        end = start + length
        if start != cursor:
            errors.append(sid + ': timeline gap or overlap.')
        cursor += length
        visual = assets.get(scene['visual_asset_id'])
        if not visual or visual['kind'] not in ('image', 'video'):
            errors.append(sid + ': invalid visual asset reference.')
        elif visual['kind'] == 'image':
            if scene['playback'] != 'still_motion' or scene['trim_start_frame'] != 0:
                errors.append(sid + ': image needs still_motion playback with zero trim.')
        else:
            available = visual['duration_frames']
            if scene['playback'] == 'still_motion':
                errors.append(sid + ': video cannot use still_motion playback.')
            if available is not None and (scene['trim_start_frame'] >= available or
                    (scene['playback'] == 'normal' and scene['trim_start_frame'] + length > available)):
                errors.append(sid + ': source video cannot cover the requested trim/playback.')
        voice = scene['voiceover']
        spoken = bool(voice['text'].strip())
        if voice['estimated_duration_frames'] > length or spoken != (voice['estimated_duration_frames'] > 0):
            errors.append(sid + ': invalid narration time budget.')
        audio = assets.get(voice['audio_asset_id']) if voice['audio_asset_id'] else None
        if voice['audio_asset_id'] and (not audio or audio['kind'] != 'audio'):
            errors.append(sid + ': invalid narration audio reference.')
        if audio and audio['duration_frames'] is not None and audio['duration_frames'] > length:
            errors.append(sid + ': narration audio is longer than its scene.')
        if voice['timing_status'] == 'aligned' and spoken and (not audio or audio['status'] != 'ready'):
            errors.append(sid + ': aligned narration needs ready audio.')
        if spoken and not scene['captions']:
            errors.append(sid + ': narration requires caption cues.')
        if spoken and voice['estimated_duration_frames'] > 0 and len(voice['text'].split()) * 60 * fps / voice['estimated_duration_frames'] > 200:
            warnings.append(sid + ': rough speech estimate exceeds 200 whitespace words/min; verify actual narration.')
        for key in ('captions', 'overlays'):
            previous_end = start
            for cue in scene[key]:
                if not cue['text'].strip() or not start <= cue['start_frame'] < cue['end_frame'] <= end:
                    errors.append(sid + ': invalid ' + key + ' text or cue interval.')
                if cue['start_frame'] < previous_end:
                    errors.append(sid + ': ' + key + ' cues overlap or are out of order.')
                previous_end = cue['end_frame']
                if key == 'captions' and len(cue['text']) > 90:
                    warnings.append(sid + ': long caption; verify actual legibility.')
        transition = scene['transition_out']
        if transition['type'] in ('cut', 'match_cut') and transition['duration_frames'] != 0:
            errors.append(sid + ': cuts need zero transition duration.')
        if transition['type'] == 'fade_to_black' and not 0 < transition['duration_frames'] < length:
            errors.append(sid + ': fade must fit inside the scene.')
    if cursor != total:
        errors.append('Scene durations must sum to format.duration_frames.')
    profile = plan.get('professional_production')
    if profile:
        scene_map = {s['scene_id']: s for s in scenes}
        hooks = {h['hook_id']: h for h in profile['hook_variants']}
        if len(hooks) != len(profile['hook_variants']):
            errors.append('Professional hook IDs must be unique.')
        selected = hooks.get(profile['selected_hook_id'])
        if not selected:
            errors.append('Selected professional hook does not exist.')
        else:
            normalized = lambda value: re.sub(r'\W+', ' ', value.casefold()).strip()
            if not normalized(scenes[0]['voiceover']['text']).startswith(normalized(selected['spoken_line'])):
                errors.append('Opening narration must begin with the selected hook.')
        payoff = scene_map.get(profile['payoff_scene_id'])
        if not payoff or payoff['beat'] != 'payoff':
            errors.append('Professional payoff must reference an actual payoff scene.')
        previous = -1
        for beat in profile['retention_beats']:
            scene = scene_map.get(beat['scene_id'])
            if not scene or scene['start_frame'] <= previous:
                errors.append('Retention beats must reference distinct scenes in timeline order.')
            if scene:
                previous = scene['start_frame']
        cta = profile['cta']
        if cta['action'] == 'none':
            if cta['text'] is not None or cta['scene_id'] is not None:
                errors.append('Absent CTA must have null text and scene.')
        elif not cta['text'] or cta['scene_id'] not in scene_map:
            errors.append('CTA requires actual text and scene reference.')
        elif cta['text'] not in (scene_map[cta['scene_id']]['voiceover']['text'] + ' ' + ' '.join(c['text'] for c in scene_map[cta['scene_id']]['overlays'])):
            errors.append('Declared CTA must occur in its scene narration or overlays.')
        if profile['content_style'] == 'commercial' and cta['action'] == 'none':
            errors.append('Commercial profile requires one relevant CTA.')
        if profile['visual_mode'] in ('photorealistic', 'real_footage') and any('local_visual' in s for s in scenes):
            errors.append('Vector prototype layers cannot satisfy a realistic production profile.')
        if plan.get('local_render', {}).get('voice_enabled') is False:
            errors.append('Professional narrated production cannot disable the requested voice.')
        if plan.get('local_render') and any(s['voiceover']['text'].strip() and not s['voiceover']['audio_asset_id'] for s in scenes):
            errors.append('Professional local rendering needs actual natural narration assets, not cue-by-cue system TTS.')
        if any(s['playback'] == 'still_motion' for s in scenes):
            warnings.append('Still-image motion is declared; review whether it satisfies the requested moving-footage quality.')
    blender=plan.get('blender_production')
    blender_route=bool(profile and profile['generation_route']=='blender_mcp')
    if blender_route != bool(blender):
        errors.append('Blender MCP route requires blender_production and the matching professional generation_route.')
    if blender:
        shot_ids=set();shot_assets=set();scene_map={s['scene_id']:s for s in scenes}
        if plan.get('local_render') or any('local_visual' in s for s in scenes):
            errors.append('Blender MCP shots cannot use the vector prototype renderer or local_visual layers.')
        for shot in blender['shots']:
            sid=shot['scene_id'];scene=scene_map.get(sid)
            if sid in shot_ids:errors.append('Duplicate Blender shot scene: '+sid)
            shot_ids.add(sid)
            if not scene:
                errors.append('Unknown Blender shot scene: '+sid);continue
            asset=assets.get(scene['visual_asset_id'])
            if not asset or asset['kind']!='video' or scene['playback']=='still_motion':
                errors.append(sid+': Blender animation needs a video asset, not a still-image substitute.');continue
            if asset['asset_id'] in shot_assets:errors.append('Blender shots need distinct visual assets; preserve shared ready footage outside the shot list.')
            shot_assets.add(asset['asset_id'])
            frames=shot['frame_end']-shot['frame_start']+1
            if frames<1 or frames!=asset['duration_frames']:
                errors.append(sid+': inclusive Blender frame range must match its video asset duration.')
        checks={c['name']:c for c in plan['production']['checks']}
        for name in ('blender_connection','blender_render'):
            if name not in checks:errors.append('Blender production requires a '+name+' check.')
            elif plan['production']['stage']=='verified' and checks[name]['status']!='passed':
                errors.append('Verified Blender production needs a passed '+name+' check.')
        if plan['production']['stage']=='verified' and (not blender['mcp_server'] or not blender['source_blend']):
            errors.append('Verified Blender production needs the observed MCP server and actual source blend path.')
    source=plan.get('source_document')
    if source:
        refs={c['claim_id']:c for c in source['citations']}
        if len(refs)!=len(source['citations']):errors.append('Duplicate PDF claim IDs.')
        if any(c['page']>source['page_count'] for c in refs.values()):errors.append('PDF citation page exceeds document size.')
        for scene in scenes:
            if any(r not in refs for r in scene.get('source_refs',[])):errors.append('Unknown PDF source reference.')
        if 'source_fidelity' not in {c['name'] for c in plan['production']['checks']}:errors.append('PDF plan requires a source_fidelity check.')
        if plan['production']['stage']=='verified' and not any(c['name']=='source_fidelity' and c['status']=='passed' and c['evidence'].strip() for c in plan['production']['checks']):errors.append('Verified PDF adaptation requires source-fidelity evidence.')
    safe = plan['creative']['safe_area_px']
    if safe['top'] + safe['bottom'] >= plan['format']['height'] or safe['left'] + safe['right'] >= plan['format']['width']:
        errors.append('Safe-area margins leave no usable picture area.')
    music_id = plan['creative']['music_asset_id']
    music = assets.get(music_id) if music_id else None
    if music_id and (not music or music['kind'] != 'audio'):
        errors.append('Invalid music asset reference.')
    if music and music['duration_frames'] is not None and music['duration_frames'] < total and not plan['creative']['music_loop']:
        errors.append('Music is shorter than timeline with looping disabled.')
    provider, production = plan['provider'], plan['production']
    if provider['adapter_status'] != 'not_configured' and (not provider['name'] or not provider['model']):
        errors.append('Configured provider needs an actual name and model.')
    checks = {c['name']: c for c in production['checks']}
    if len(checks) != len(production['checks']):
        errors.append('Production check names must be unique.')
    for key in ('duration', 'visual_quality', 'audio_sync', 'caption_legibility', 'rights'):
        if key not in checks:
            errors.append('Missing production check: ' + key)
    for check in checks.values():
        if check['status'] == 'passed' and not check['evidence'].strip():
            errors.append('Passed check needs evidence: ' + check['name'])
    if provider['adapter_status'] == 'verified' and checks.get('provider_adapter', {}).get('status') != 'passed':
        errors.append('Verified adapter needs a passed provider_adapter check.')
    stage = production['stage']
    if stage != 'planned':
        if any(a['status'] != 'ready' for a in assets.values()):
            errors.append('Post-planning stage requires all registered assets ready.')
        for scene in scenes:
            v = scene['voiceover']
            if v['text'].strip() and (not v['audio_asset_id'] or (stage == 'verified' and v['timing_status'] != 'aligned')):
                errors.append(scene['scene_id'] + ': narration needs ready audio; verified timing must be aligned.')
    if stage in ('planned', 'assets_ready') and (production['rendered_file'] is not None or production['actual_duration_frames'] is not None):
        errors.append('Pre-render stage must not claim rendered media.')
    if stage in ('rendered', 'verified') and (not production['rendered_file'] or production['actual_duration_frames'] is None):
        errors.append('Rendered stage requires an actual output reference and measured duration.')
    if production['actual_duration_frames'] is not None and production['actual_duration_frames'] != total:
        errors.append('Measured output duration differs from timeline.')
    if profile:
        for name in ('voice_naturalness', 'visual_realism', 'hook_payoff', 'brand_and_claims'):
            if name not in checks:
                errors.append('Professional production needs a check: ' + name)
            elif stage == 'verified' and checks[name]['status'] != 'passed':
                errors.append('Verified professional production needs a passed check: ' + name)
    if stage == 'verified':
        if any(a['rights_status'] != 'cleared' for a in assets.values()):
            errors.append('Verified video needs cleared asset rights.')
        for key in ('duration', 'visual_quality', 'audio_sync', 'caption_legibility', 'rights'):
            if checks.get(key, {}).get('status') != 'passed':
                errors.append('Verified stage requires a passed ' + key + ' check.')
    if provider['adapter_status'] == 'not_configured':
        warnings.append('Blender MCP connection and actual rendering remain unverified.' if blender_route else 'Provider-independent plan; compatibility with a generation API is not established.')
    if not plan['brief']['fiction'] and not plan['publication']['sources']:
        warnings.append('No nonfiction sources recorded; verify factual claims.')
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--require-professional', action='store_true', help='Require the professional creative/automation profile.')
    args = parser.parse_args()
    try:
        plan = load_json(args.plan)
        schema = load_json(Path(__file__).resolve().parents[1] / 'assets/video.schema.json')
        errors, warnings = validate(plan, schema)
        if args.require_professional and (not isinstance(plan, dict) or 'professional_production' not in plan):
            errors.append('Professional production profile is required for this request.')
        settings = plan.get('format', {}) if isinstance(plan, dict) else {}
        settings = settings if isinstance(settings, dict) else {}
        frames, fps = settings.get('duration_frames'), settings.get('fps')
        duration = frames / fps if type(frames) is int and type(fps) is int and fps else None
        result = {'valid_plan': not errors, 'duration_seconds': duration, 'errors': errors, 'warnings': warnings}
    except (OSError, ValueError, KeyError) as error:
        result = {'valid_plan': False, 'duration_seconds': None, 'errors': [str(error)], 'warnings': []}
    result['scope'] = 'Bundled schema subset and timeline only; no assets, speech or rendered video inspected.'
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print('VALID PLAN' if result['valid_plan'] else 'INVALID PLAN')
        for key in ('errors', 'warnings'):
            for message in result[key]:
                print(key.upper() + ': ' + message)
        print(result['scope'])
    return 0 if result['valid_plan'] else 1


if __name__ == '__main__':
    sys.exit(main())
