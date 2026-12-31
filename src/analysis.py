"""Correlates synthetic purple-team events against bounded detection expectations and distinguishes missing telemetry from missing alerts."""
from .core import InputError, positive_int, require_object, rows, text, timestamp, unique


def assess(data):
    require_object(data, {'expectations', 'events', 'alerts'}, 'notebook')
    tests, ids = {}, set()
    for row in rows(data['expectations'], 'expectations'):
        require_object(row, {'id', 'start', 'end', 'event_type', 'max_latency_seconds'}, 'expectation')
        tid = unique(row['id'], ids, 'test ID')
        start, end = timestamp(row['start'], 'start'), timestamp(row['end'], 'end')
        if start >= end:
            raise InputError('expectation: invalid time window')
        tests[tid] = (start, end, text(row['event_type'], 'event kind'), positive_int(row['max_latency_seconds'], 'max latency', 86400))
    events, event_ids = {}, set()
    if not isinstance(data['events'], list) or len(data['events']) > 10000:
        raise InputError('events must be an array of at most 10000 entries')
    if not isinstance(data['alerts'], list) or len(data['alerts']) > 10000:
        raise InputError('alerts must be an array of at most 10000 entries')
    for row in data['events']:
        require_object(row, {'id', 'test', 'kind', 'at'}, 'event')
        eid = unique(row['id'], event_ids, 'event ID')
        tid = text(row['test'], 'test reference')
        if tid not in tests:
            raise InputError('event references undefined test')
        events[eid] = (tid, text(row['kind'], 'event kind'), timestamp(row['at'], 'event time'))
    alert_ids, alert_times = set(), {}
    for row in data['alerts']:
        require_object(row, {'id', 'event_id', 'at'}, 'alert')
        unique(row['id'], alert_ids, 'alert ID')
        eid = text(row['event_id'], 'event reference')
        if eid not in events:
            raise InputError('alert references unknown event')
        at = timestamp(row['at'], 'alert time')
        if at < events[eid][2]:
            raise InputError('alert predates its evidence event')
        alert_times[eid] = min(at, alert_times.get(eid, at))
    observed_by_test = {tid: [] for tid in tests}
    for eid, (tid, kind, at) in events.items():
        start, end, expected_kind, _ = tests[tid]
        if kind == expected_kind and start <= at < end:
            observed_by_test[tid].append((eid, at))
    findings = []
    for tid, (_, _, _, max_latency) in sorted(tests.items()):
        observed = observed_by_test[tid]
        # Every matching event must be accounted for. The worst event-level latency is used.
        latencies = [(alert_times[eid] - at).total_seconds() for eid, at in observed if eid in alert_times]
        if not observed:
            state = 'telemetry_missing'
        elif len(latencies) != len(observed):
            state = 'alert_missing'
        elif max(latencies) > max_latency:
            state = 'detection_delayed'
        else:
            state = 'detection_timely'
        findings.append({'test': tid, 'status': state, 'matched_events': len(observed),
                         'matched_alerts': len(latencies), 'worst_latency_seconds': max(latencies) if latencies else None})
    return {'mode': 'synthetic-offline', 'tests': len(findings),
            'timely_detection_count': sum(f['status'] == 'detection_timely' for f in findings), 'findings': findings}
