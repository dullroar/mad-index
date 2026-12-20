"""Run me when: I run the sealed 2026 retrospective validation study.

Offline, preregistered validation; inputs and outputs stay external.
"""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import re
from statistics import median

from mad_index.collect import kev, ofr, gfz_kp, ioda_bgp, stb_rail
from mad_index.config import canonical_hash, validate_roster
from mad_index.normalize.records import Observation, Snapshot, Selection
from mad_index.normalize.weekly import aggregate
from mad_index.score.baseline import Reference, midrank
from mad_index.score.composite import _reference, arithmetic_summary

ROOT = Path(__file__).resolve().parents[1]
START, END = date(2026, 1, 5), date(2026, 12, 14)
SOURCES = ('cisa_kev', 'ofr_fsi', 'gfz_kp', 'ioda_bgp', 'stb_rail', 'ucdp_ged')
METRICS = ('CYB-01', 'FIN-01', 'HAZ-KP-01', 'NET-BGP-VIS-01', 'LOG-STB-01', 'GEO-UCDP-WEEK-01')


def _unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('duplicate JSON key')
        result[k] = v
    return result


def _json(data):
    return json.loads(data, object_pairs_hook=_unique, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def _utc(value):
    if not isinstance(value, str):
        raise ValueError('UTC timestamp required')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.utcoffset() != timedelta(0):
        raise ValueError('UTC timestamp required')
    return result.astimezone(timezone.utc)


def _fraction(value):
    if value is None:
        return None
    value = Fraction(value)
    return {'numerator': value.numerator, 'denominator': value.denominator}


def _reference_inputs(protocol, method, directory):
    cfg = canonical_hash(method)
    if (cfg != protocol['method_sha256'] or method['method_id'] != protocol['method_id']
            or method['version'] != protocol['method_version'] or validate_roster(method) != METRICS):
        raise ValueError('method mismatch')
    identity_bytes = (directory / 'identity.json').read_bytes()
    if hashlib.sha256(identity_bytes).hexdigest() != protocol['reference_release_id']:
        raise ValueError('reference release identity mismatch')
    identity = _json(identity_bytes)
    if identity.get('references') != protocol['reference_sha256'] or identity.get('manifest', {}).get('config_sha256') != cfg or identity.get('schema_version') != 3:
        raise ValueError('reference release mismatch')
    refs, weekly = {}, {}
    for spec in method['metrics']:
        metric = spec['id']
        raw = (directory / ('reference_' + metric + '.json')).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != protocol['reference_sha256'][metric]:
            raise ValueError('reference digest mismatch')
        doc = _json(raw)
        vals = tuple(Fraction(x['numerator'], x['denominator']) for x in doc['eligible'])
        ref = Reference(raw, digest, vals, not doc['eligibility_reasons'], ','.join(doc['eligibility_reasons']) or None,
                        doc['synthetic_test'], metric, cfg, method['version'])
        calendar = method['calendar']['id'] if metric == 'FIN-01' else None
        _reference(ref, metric, cfg, method['version'], spec['unit'], calendar, method['method_id'], method)
        if (doc['start'] != protocol['reference_start'] or doc['end_exclusive'] != protocol['reference_end_exclusive']
                or ref.synthetic_test is not False or not ref.eligible or len(vals) < protocol['minimum_reference_weeks'] or len(set(vals)) < 2):
            raise ValueError('reference ineligible')
        refs[metric] = ref
        weekly[metric] = {date.fromisoformat(x['week']): Fraction(x['numerator'], x['denominator']) for x in doc['eligible']}
    return refs, weekly


def _load_inputs(manifest):
    if not isinstance(manifest, dict) or set(manifest) != {'version', 'sources'} or type(manifest['version']) is not int or manifest['version'] != 1:
        raise ValueError('invalid manifest')
    entries = manifest['sources']
    if not isinstance(entries, dict) or set(entries) != set(SOURCES) or entries['ucdp_ged'] is not None:
        raise ValueError('invalid source roster')
    output = {}
    for sid in SOURCES:
        item = entries[sid]
        if item is None:
            output[sid] = None
            continue
        if not isinstance(item, dict) or set(item) != {'path', 'sha256', 'first_seen_at', 'source_release_at'} or not isinstance(item['path'], str) or not item['path'] or not isinstance(item['sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', item['sha256']):
            raise ValueError('invalid source pin')
        seen = _utc(item['first_seen_at'])
        release = _utc(item['source_release_at']) if item['source_release_at'] is not None else None
        if release is not None and release > seen:
            raise ValueError('release after receipt')
        path = Path(item['path'])
        if not path.is_absolute() or path.resolve().is_relative_to(ROOT):
            raise ValueError('source path must be external')
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != item['sha256']:
            raise ValueError('source digest mismatch')
        output[sid] = (data, seen, release, item['sha256'])
    return output


def _source_series(sid, source, method):
    if source is None:
        return {}, 'annual_release_ends_2025' if sid == 'ucdp_ged' else 'source_unavailable'
    data, seen, release, digest = source
    weeks = [START + timedelta(weeks=i) for i in range(49)]
    try:
        if sid == 'cisa_kev':
            catalog = kev.parse_catalog(data)
            if release is None or catalog.released_at != release or release > seen:
                raise ValueError('release mismatch')
            record = {'source_id': sid, 'status': 'ok', 'retrieval_id': 1, 'sha256': digest, 'length': len(data), 'first_seen_at': seen.isoformat(), 'source_release_at': release.isoformat()}
            items = kev.observations(data, record, snapshot_mode='current', vintage='retrospective')
            coverage_end = min(release.date(), END)
            return {w: (kev.weekly_count(items, w, w + timedelta(days=7), coverage_start=START, coverage_end=coverage_end), None, {}) if w + timedelta(days=7) <= coverage_end else (None, 'coverage_unverified', {}) for w in weeks}, None
        if sid == 'ofr_fsi':
            observations = ofr.parse(data)
            if any(d > seen.date() or (release is not None and d > release.date()) for d in observations):
                raise ValueError('future observation')
            snap = {'retrieval_id': 1, 'first_seen_at': seen, 'observations': observations}
            results = {}
            for w in weeks:
                r = ofr.weekly(snap, method['calendar'], w, vintage='retrospective')
                results[w] = (r['mean'], r['reason'], {'expected_count': len(r['expected']), 'valid_count': (0 if r['reason'] == 'week_not_complete' else len(r['expected']) - len(r['missing'])), 'missing_dates': [d.isoformat() for d in r['missing']], 'excluded': {d.isoformat(): _fraction(v) for d, v in r['excluded'].items()}})
            return results, None
        if sid == 'gfz_kp':
            slots = gfz_kp.parse_slots(data)
            first = datetime.combine(START, datetime.min.time(), timezone.utc)
            end = datetime.combine(END, datetime.min.time(), timezone.utc)
            if any(not first <= t < end for t in slots):
                raise ValueError('Kp slot outside frozen holdout')
            cfg = canonical_hash(method)
            observations = tuple(Observation(sid, t.strftime('%Y-%m-%dT%H:%M:%SZ'), t.date(), slot.value if slot.eligible else None, 'kp-index', 1, digest, cfg, 'validation', 'current', release, seen, 'valid', None) for t, slot in slots.items())
            snap = Snapshot(sid, 1, digest, cfg, 'validation', 'current', release, seen, 'retrospective', 'valid', None, observations)
            selection = Selection(snap, 'valid', None, 'retrospective', None)
            result = {}
            for w in weeks:
                if seen < datetime.combine(w + timedelta(days=7), datetime.min.time(), timezone.utc):
                    result[w] = (None, 'week_not_complete', {'expected_count': 56, 'valid_count': 0})
                    continue
                item = aggregate(selection, 'HAZ-KP-01', w, evaluated_at=seen, config_hash=cfg)
                result[w] = (item.value, item.reason, {'expected_count': item.expected_count, 'valid_count': item.valid_count, 'missing_dates': [d.isoformat() for d in item.missing_dates]})
            return result, None
        if sid in ('ioda_bgp', 'stb_rail'):
            parser, label = (ioda_bgp.parse_period, 'holdout-raw') if sid == 'ioda_bgp' else (stb_rail.parse_period, 'holdout')
            measurements, latest = parser(data, START, END, label_prefix=label)
            if latest is None or latest > seen:
                raise ValueError('page receipt mismatch')
            if [x.start for x in measurements] != weeks:
                raise ValueError('period roster mismatch')
            return {x.start: (x.value, x.reason, {'expected_count': x.expected_count, 'valid_count': x.valid_count,
                     'coverage_start': x.coverage_start.isoformat(), 'coverage_end': x.coverage_end.isoformat(), 'diagnostics': list(x.diagnostics)}) for x in measurements}, None
    except (ValueError, TypeError, KeyError, OverflowError, UnicodeError):
        return {}, 'source_schema_or_provenance_invalid'
    return {}, 'source_unavailable'


def _rank(values):
    result = {}
    for key, value in values.items():
        result[key] = Fraction(2 * sum(x < value for x in values.values()) + sum(x == value for x in values.values()) + 1, 2)
    return result


def _spearman(left, right, minimum):
    keys = sorted(set(left) & set(right))
    if len(keys) < 2:
        return {'pairs': len(keys), 'rho': None, 'flag': 'not_evaluable'}
    a = _rank({k: left[k] for k in keys}); b = _rank({k: right[k] for k in keys})
    ma, mb = sum(a.values(), Fraction()) / len(keys), sum(b.values(), Fraction()) / len(keys)
    cov = sum(((a[k] - ma) * (b[k] - mb) for k in keys), Fraction())
    va = sum(((a[k] - ma) ** 2 for k in keys), Fraction()); vb = sum(((b[k] - mb) ** 2 for k in keys), Fraction())
    if not va or not vb:
        return {'pairs': len(keys), 'rho': None, 'flag': 'undefined_constant'}
    with localcontext() as ctx:
        ctx.prec = 40
        dec = lambda x: Decimal(x.numerator) / Decimal(x.denominator)
        rho = dec(cov) / (dec(va) * dec(vb)).sqrt()
        text = str(rho.quantize(Decimal('0.000000000001')))
    flag = ('flag' if cov * cov * 25 >= va * vb * 16 else 'clear') if len(keys) >= minimum else 'not_evaluable'
    return {'pairs': len(keys), 'rho': text, 'flag': flag}


def evaluate(protocol, method, manifest, reference_dir):
    if (protocol['holdout_start'] != START.isoformat() or protocol['holdout_end_exclusive'] != END.isoformat()
            or protocol['week_count'] != 49 or protocol['recent_week_count'] != 8):
        raise ValueError('unexpected protocol')
    refs, development = _reference_inputs(protocol, method, Path(reference_dir))
    inputs = _load_inputs(manifest)
    if inputs['cisa_kev'] is not None:
        data, seen, release, _ = inputs['cisa_kev']
        try:
            catalog = kev.parse_catalog(data)
        except (ValueError, TypeError):
            catalog = None
        if catalog is not None and (release is None or catalog.released_at != release):
            raise ValueError('catalog release pin mismatch')
    series, source_status = {}, {}
    for sid in SOURCES:
        series[sid], reason = _source_series(sid, inputs[sid], method)
        source_status[sid] = {'reason': reason, 'receipt': None if inputs[sid] is None else {'sha256': inputs[sid][3], 'first_seen_at': inputs[sid][1].isoformat(), 'source_release_at': inputs[sid][2].isoformat() if inputs[sid][2] else None}}
    records, raw_by_metric, rank_by_metric = [], {m: {} for m in METRICS}, {m: {} for m in METRICS}
    alternate = {}
    for m in METRICS:
        vals = [v for d, v in development[m].items() if date(2024, 1, 1) <= d < date(2025, 12, 29)]
        alternate[m] = vals if len(vals) >= 104 and len(set(vals)) >= 2 else None
    for index in range(49):
        week = START + timedelta(weeks=index)
        components, ranks = {}, []
        for sid, metric in zip(SOURCES, METRICS):
            value, reason, evidence = series[sid].get(week, (None, source_status[sid]['reason'] or 'week_unavailable', {}))
            if metric == 'LOG-STB-01' and week.isoformat() in protocol['rail_unknown_weeks']:
                value, reason = None, 'csxt_completeness_unverified'
            percentile = midrank(value, refs[metric]) if value is not None else None
            if value is not None:
                raw_by_metric[metric][week] = Fraction(value); rank_by_metric[metric][week] = percentile; ranks.append(percentile)
            components[metric] = {'raw': _fraction(value), 'percentile': _fraction(percentile), 'reason': reason, 'evidence': evidence}
        summary = arithmetic_summary(ranks, 6)
        ranked = {m: rank_by_metric[m].get(week) for m in METRICS}
        sensitivity = {}
        for metric in METRICS:
            doubled = (sum(ranks, Fraction()) + ranked[metric]) / 7 if len(ranks) == 6 else None
            retained = [ranked[m] for m in METRICS if m != metric]
            loo = sum(retained, Fraction()) / 5 if all(x is not None for x in retained) else None
            reference_values = refs[metric].values
            med = median(reference_values); mad = median([abs(v-med) for v in reference_values])
            z = (raw_by_metric[metric][week] - med) / mad if week in raw_by_metric[metric] and mad else None
            alt = alternate[metric]
            alt_rank = None
            if alt is not None and week in raw_by_metric[metric]:
                x = raw_by_metric[metric][week]
                alt_rank = Fraction(100 * (2 * sum(v < x for v in alt) + sum(v == x for v in alt)), 2 * len(alt))
            sensitivity[metric] = {'double_weight': _fraction(doubled), 'leave_one_out': _fraction(loo), 'robust_z': _fraction(z), 'robust_z_reason': 'zero_mad' if not mad else ('missing_input' if week not in raw_by_metric[metric] else None), 'alternate_2024_2025_rank': _fraction(alt_rank), 'alternate_reason': 'insufficient_or_constant_reference' if alt is None else ('missing_input' if week not in raw_by_metric[metric] else None)}
        max_rank = max(ranks) if ranks else None
        records.append({'week_start': week.isoformat(), 'week_end_exclusive': (week + timedelta(days=7)).isoformat(), 'cutoff': datetime.combine(week + timedelta(days=11), datetime.min.time(), timezone.utc).replace(hour=18).isoformat(), 'components': components, 'score': _fraction(summary['value']), 'bounds': {'lower': _fraction(summary['lower']), 'upper': _fraction(summary['upper'])}, 'coverage': {'eligible': len(ranks), 'target': 6}, 'maximum': _fraction(max_rank), 'maximum_metrics': [m for m in METRICS if ranked[m] is not None and ranked[m] == max_rank], 'breadth': summary['breadth'], 'concurrence': summary['concurrence'], 'concurrence_partial': summary['concurrence_partial'], 'sensitivity': sensitivity})
    quality = {}
    for m in METRICS:
        missing = [r['components'][m]['reason'] for r in records]
        longest = run = 0
        for reason in missing:
            run = run + 1 if reason is not None else 0
            longest = max(longest, run)
        scores = list(rank_by_metric[m].values())
        endpoints = sum(x in (0, 100) for x in scores)
        counts = Counter(refs[m].values)
        quality[m] = {'eligible_weeks': len(scores), 'missing_reasons': dict(sorted(Counter(x for x in missing if x is not None).items())), 'longest_missing_run': longest, 'reference_distinct': len(counts), 'reference_max_tie': max(counts.values()), 'holdout_distinct': len(set(scores)), 'holdout_max_tie': max(Counter(scores).values()) if scores else None, 'endpoint_count': endpoints, 'endpoint_saturation_flag': 5 * endpoints > len(scores) if scores else None}
    cases = []
    by_date = {r['week_start']: r for r in records}
    for case in protocol['cases']:
        items = [by_date[d]['components'][case['metric']] for d in [case['week'], *case['controls']]]
        vals = [None if x['percentile'] is None else Fraction(x['percentile']['numerator'], x['percentile']['denominator']) for x in items]
        verdict = ('not_assessable' if any(v is None for v in vals) else ('pass' if vals[0] > vals[1] and vals[0] > vals[2] else 'fail')) if case['expectation'] == 'higher_than_both_controls' else 'context_only'
        case_dates = [case['week'], *case['controls']]
        context = [{'week': d, 'headline': by_date[d]['score'], 'maximum': by_date[d]['maximum'], 'breadth': by_date[d]['breadth'], 'coverage': by_date[d]['coverage']} for d in case_dates]
        cases.append({'id': case['id'], 'metric': case['metric'], 'week': case['week'], 'controls': case['controls'], 'expectation': case['expectation'], 'source': case['source'], 'description': case['description'], 'components': items, 'context': context, 'availability': 'complete' if all(v is not None for v in vals) else 'missing', 'verdict': verdict})
    pairs = {}
    for left, right in itertools.combinations(METRICS, 2):
        pairs[left + '|' + right] = {'development': _spearman(development[left], development[right], protocol['correlation_minimum_pairs']), 'holdout': _spearman(raw_by_metric[left], raw_by_metric[right], protocol['correlation_minimum_pairs'])}
    complete = sum(r['score'] is not None for r in records)
    longest = run = 0
    for record in records:
        run = run + 1 if record['score'] is None else 0
        longest = max(longest, run)
    return {'schema_version': 1, 'vintage': 'latest-revised-retrospective', 'method_sha256': protocol['method_sha256'], 'reference_release_id': protocol['reference_release_id'], 'reference_sha256': protocol['reference_sha256'], 'source_status': source_status, 'holdout_start': START.isoformat(), 'holdout_end_exclusive': END.isoformat(), 'weeks': records, 'recent_weeks': [r['week_start'] for r in records[-8:]], 'complete_baskets': complete, 'longest_incomplete_run': longest, 'minimum_complete_baskets': protocol['minimum_complete_baskets'], 'coverage_pass': complete >= protocol['minimum_complete_baskets'], 'quality': quality, 'cases': cases, 'cyber_case_disposition': protocol['cyber_case_disposition'], 'correlations': pairs, 'limitations': ['Retrospective current receipts do not establish historical cutoff availability.', 'GEO annual 26.1 ends in 2025; no 2026 GEO value is inferred.', 'Seasonal references cannot meet the fixed minimum and are unavailable.', 'Diagnostic sensitivity is not a forecast or causal claim.']}


def _is_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _external_file(path):
    if not isinstance(path, str) or not path:
        raise ValueError("external path required")
    path = Path(path)
    if not path.is_absolute() or path.resolve().is_relative_to(ROOT):
        raise ValueError("external path required")
    return path


def _verify_seal(seal_bytes, protocol_bytes, protocol, seal_dir):
    seal = _json(seal_bytes)
    if (not isinstance(seal, dict) or set(seal) != {"version", "protocol_sha256", "repo_sha256", "external_sha256", "reference_sha256"}
            or type(seal["version"]) is not int or seal["version"] != 1
            or seal["protocol_sha256"] != hashlib.sha256(protocol_bytes).hexdigest()
            or seal["reference_sha256"] != protocol["reference_sha256"]):
        raise ValueError("invalid freeze seal")
    expected = {"scripts/validation_holdout.py", "methodology/experimental-6.yaml",
                "methodology/experimental-6.schema.json", "sources/experimental-6.yaml"}
    expected.update(p.relative_to(ROOT).as_posix() for p in (ROOT / "src/mad_index").rglob("*.py"))
    repo = seal["repo_sha256"]
    if not isinstance(repo, dict) or set(repo) != expected:
        raise ValueError("invalid sealed repository roster")
    for name, digest in repo.items():
        if not _is_digest(digest) or hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError("sealed repository changed")
    external = seal["external_sha256"]
    external_names = {"acquire_holdout.py", "kev_asof.py", "bounded.py", "seal.py", "attest_inputs.py"}
    if not isinstance(external, dict) or set(external) != external_names:
        raise ValueError("invalid sealed external roster")
    for name, digest in external.items():
        target = (seal_dir / "probes" / name).resolve()
        if not target.is_relative_to((seal_dir / "probes").resolve()) or not _is_digest(digest) or hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError("sealed acquisition script changed")
    return seal


def _verify_acquisition(record_bytes, manifest_bytes, seal_bytes):
    record, manifest = _json(record_bytes), _json(manifest_bytes)
    if (not isinstance(record, dict) or set(record) != {"version", "manifest_sha256", "seal_sha256", "sources", "receipt_ledgers"}
            or type(record["version"]) is not int or record["version"] != 1
            or record["manifest_sha256"] != hashlib.sha256(manifest_bytes).hexdigest()
            or record["seal_sha256"] != hashlib.sha256(seal_bytes).hexdigest()):
        raise ValueError("invalid acquisition record")
    if not isinstance(manifest, dict) or set(manifest) != {"version", "sources"} or type(manifest["version"]) is not int or manifest["version"] != 1:
        raise ValueError("invalid input manifest")
    sources, pins, ledgers = record["sources"], manifest["sources"], record["receipt_ledgers"]
    if not isinstance(sources, dict) or not isinstance(pins, dict) or set(sources) != set(SOURCES) or set(pins) != set(SOURCES) or sources["ucdp_ged"] is not None or pins["ucdp_ged"] is not None or not isinstance(ledgers, dict):
        raise ValueError("invalid acquisition source roster")
    ledger_hashes = set()
    for label, ledger in ledgers.items():
        if not isinstance(label, str) or not label or not isinstance(ledger, dict) or set(ledger) != {"path", "sha256"} or not _is_digest(ledger["sha256"]):
            raise ValueError("invalid receipt ledger")
        if hashlib.sha256(_external_file(ledger["path"]).read_bytes()).hexdigest() != ledger["sha256"]:
            raise ValueError("receipt ledger mismatch")
        ledger_hashes.add(ledger["sha256"])
    for sid in SOURCES:
        source, pin = sources[sid], pins[sid]
        if source is None or pin is None:
            if source is not None or pin is not None:
                raise ValueError("source availability mismatch")
            continue
        if (not isinstance(source, dict) or set(source) != {"sha256", "first_seen_at", "source_release_at", "evidence_sha256"}
                or not isinstance(pin, dict) or set(pin) != {"path", "sha256", "first_seen_at", "source_release_at"}
                or any(source[k] != pin[k] for k in ("sha256", "first_seen_at", "source_release_at"))
                or not _is_digest(source["evidence_sha256"]) or source["evidence_sha256"] not in ledger_hashes):
            raise ValueError("source attestation mismatch")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--reference-dir', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--seal', required=True)
    parser.add_argument('--acquisition-record', required=True)
    args = parser.parse_args(argv)
    try:
        manifest_path, ref_dir, output, seal_path, acquisition_path = (Path(x).resolve() for x in (args.manifest, args.reference_dir, args.output, args.seal, args.acquisition_record))
        if any(p.is_relative_to(ROOT) for p in (manifest_path, ref_dir, output, seal_path, acquisition_path)) or output in (manifest_path, seal_path, acquisition_path) or output.is_relative_to(ref_dir):
            raise ValueError('external paths required')
        manifest_bytes = manifest_path.read_bytes()
        seal_bytes = seal_path.read_bytes()
        record_bytes = acquisition_path.read_bytes()
        protocol_bytes = (ROOT / 'plans/validation-shadow/protocol.json').read_bytes()
        protocol = _json(protocol_bytes)
        _verify_seal(seal_bytes, protocol_bytes, protocol, seal_path.parent)
        manifest = _verify_acquisition(record_bytes, manifest_bytes, seal_bytes)
        method = _json((ROOT / 'methodology/experimental-6.yaml').read_bytes())
        result = evaluate(protocol, method, manifest, ref_dir)
        result['protocol_sha256'] = hashlib.sha256(protocol_bytes).hexdigest()
        result['input_manifest_sha256'] = hashlib.sha256(manifest_bytes).hexdigest()
        result['freeze_seal_sha256'] = hashlib.sha256(seal_bytes).hexdigest()
        result['acquisition_record_sha256'] = hashlib.sha256(record_bytes).hexdigest()
        data = (json.dumps(result, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False) + '\n').encode()
        with output.open('xb') as stream:
            stream.write(data)
        return 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError, json.JSONDecodeError):
        return 3


if __name__ == '__main__':
    raise SystemExit(main())
