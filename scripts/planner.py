"""Technical calendar and finalized tactic-count helper, not a new method."""
import argparse
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import unicodedata
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys



if sys.platform == 'win32':
    from zoneinfo import reset_tzpath, TZPATH
    candidates = Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/tzdata/zoneinfo'
    if (candidates/'Asia/Yekaterinburg').is_file():
        reset_tzpath([*TZPATH,str(candidates)])

DEFAULT_ZONE = 'Asia/Yekaterinburg'


def iso(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
        raise ValueError('Use YYYY-MM-DD')
    return date.fromisoformat(value)


def integer(x, name, low=0, high=None):
    if type(x) is not int or x < low or (high is not None and x > high):
        raise ValueError('Invalid '+name)
    return x


def ident(row):
    if not isinstance(row, dict) or not isinstance(row.get('id'), str):
        raise ValueError('String id required')
    k = unicodedata.normalize('NFKC', row['id']).strip().casefold()
    if not k or any(unicodedata.category(c).startswith('C') for c in k):
        raise ValueError('Empty or ambiguous tactic id')
    return k


def indexed(rows):
    if not isinstance(rows, list):
        raise ValueError('Expected array')
    out = {}
    for row in rows:
        k = ident(row)
        if k in out:
            raise ValueError('Duplicate tactic id')
        out[k] = row
    return out


def calendar(start, on=None, zone=DEFAULT_ZONE):
    first = iso(start)
    tz = ZoneInfo(zone)
    today = iso(on) if on is not None else datetime.now(tz).date()
    weeks = []
    for number in range(1,14):
        begin = first + timedelta(days=(number-1)*7)
        weeks.append(dict(week=number, start=begin.isoformat(),
                          end=(begin + timedelta(days=6)).isoformat(),
                          kind='execution' if number <= 12 else 'transition'))
    index = (today-first).days//7+1
    phase = 'before' if index<1 else 'closed' if index>13 else weeks[index-1]['kind']
    return dict(start=start,execution_end=weeks[11]['end'],weeks=weeks,next_cycle_start=None,
                local_date=today.isoformat(),zone=zone,phase=phase,current_week=index if 1<=index<=13 else None)


def select(plan, week, on=None):
    if not isinstance(plan,dict):
        raise ValueError('Expected the agreed plan')
    dates = calendar(plan['start'], on, plan.get('zone', DEFAULT_ZONE))
    if week is None:
        week = dates['current_week']
    integer(week,'execution week (1..12)',1,12)
    if not isinstance(plan.get('changes',[]),list):
        raise ValueError('Expected ordered plan changes')
    version=0
    active=plan['tactics']
    last=0
    for i,change in enumerate(plan.get('changes',[]),1):
        effective=integer(change['from_week'],'change week',1,12)
        if effective<last:
            raise ValueError('Changes must be chronological')
        last=effective
        if effective<=week:
            active=change['tactics']
            version=i
    dates['version']=version
    tasks = {}
    for k,row in indexed(active).items():
        weeks = row['weeks']
        if not isinstance(weeks,list) or not weeks:
            raise ValueError('Explicit week numbers required')
        for w in weeks: integer(w,'assigned week',1,12)
        if len(weeks)!=len(set(weeks)):
            raise ValueError('Repeated assignment in one week')
        if type(row.get('key',False)) is not bool:
            raise ValueError('key must be boolean')
        if 'min_count' in row: integer(row['min_count'],'min_count',1)
        if 'minutes' in row: integer(row['minutes'],'minutes',1)
        if week in weeks: tasks[k]=row
    return dates,week,tasks


def count_statuses(rows):
    pending = [r['id'] for r in rows if r['status'] in ('unknown','partial')]
    done = sum(r['status']=='done' for r in rows)
    percent = None
    if rows and not pending:
        percent = float((Decimal(done)*100/Decimal(len(rows))).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
    return dict(planned_tactics=len(rows), done_tactics=done, unresolved=pending, percent=percent,
                state='no_plan' if not rows else 'needs_clarification' if pending else 'final',
                unit='planned_tactic',book_reference_percent=85,guarantees_result=False)


def review(req):
    if not isinstance(req,dict):
        raise ValueError('A status list alone cannot establish the plan: provide plan and report')
    plan = req['plan']
    dates,week,tasks=select(plan,req.get('week'),req.get('on'))
    period=dates['weeks'][week-1]
    result=dict(cycle_start=plan['start'],revision=dates['version'],period=period,zone=dates['zone'],
                as_of=dates['local_date'],calendar_phase=dates['phase'],
                current_week=dates['current_week'],planned_ids=list(tasks))
    budget=req.get('available_minutes')
    if budget is not None: integer(budget,'available_minutes')
    known=sum(t.get('minutes',0) for t in tasks.values())
    unknown=[k for k,t in tasks.items() if 'minutes' not in t]
    result.update(known_minutes=known, duration_unknown=unknown,
        overload_minutes=max(0,known-budget) if budget is not None and (not unknown or known>budget) else None,
        load='over' if budget is not None and known>budget else
        'unknown' if budget is None or unknown else 'within_total')
    if 'report' not in req:
        return result
    report=req['report']
    if not isinstance(report,dict) or report.get('cycle_id')!=plan.get('cycle_id'):
        raise ValueError('Wrong cycle id')
    if integer(report.get('revision',0),'revision')!=dates['version']:
        raise ValueError('Report and plan revision differ')
    if (not isinstance(report,dict) or report.get('start')!=plan['start']
        or integer(report.get('week'),'report week',1,12)!=week):
        raise ValueError('Report belongs to another cycle or week')
    statuses=indexed(report['items'])
    if statuses.keys()-tasks.keys():
        raise ValueError('Unplanned or foreign tactic: reconcile with approved week')
    rows=[]
    missing=[]
    conflicts=[]
    for k,t in tasks.items():
        row=statuses.get(k)
        if row is None:
            missing.append(k)
            row={'status':'unknown'}
        if set(row)-{'id','status','actual','week','start'}:
            raise ValueError('Unexpected status fields; criteria belong in plan')
        if integer(row.get('week',week),'item week',1,12)!=week or row.get('start',plan['start'])!=plan['start']:
            raise ValueError('Item belongs to another cycle or week')
        status=row['status']
        if status not in ('done','not_done','partial','unknown'):
            raise ValueError('Explicit status required')
        if 'actual' in row:
            actual=integer(row['actual'],'actual')
            if 'min_count' in t and status in ('done','not_done') and (actual>=t['min_count'])!=(status=='done'):
                status='unknown'
                conflicts.append(k)
        rows.append(dict(id=k,status=status))
    result.update(count_statuses(rows))
    result.update(missing=missing, conflicts=conflicts,
        key_missed=[r['id'] for r in rows if r['status']=='not_done' and tasks[r['id']].get('key')],
        key_unresolved=[k for k in result['unresolved'] if tasks[k].get('key')])
    if dates['local_date'] < period['start'] and statuses:
        raise ValueError('Future week cannot be scored as actual')
    if result['state']=='final' and (dates['local_date']<period['end'] or
            dates['local_date']==period['end'] and report.get('closed') is not True):
        result['state']='in_progress'
    return result


def score(req):
    if not isinstance(req,dict) or 'report' not in req:
        raise ValueError('Use the agreed plan plus report as in references/continuity.md. Do not recreate the plan from the report.')
    return review(req)


def no_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('Repeated JSON field: '+k)
        out[k]=v
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest='command',required=True)
    p=subs.add_parser('calendar')
    p.add_argument('start')
    p.add_argument('--on')
    p.add_argument('--zone',default=DEFAULT_ZONE)
    for name in ('week','score'):
        subs.add_parser(name).add_argument('json_file',nargs='?',default='-')
    args=parser.parse_args()
    try:
        if args.command=='calendar':
            result=calendar(args.start,args.on,args.zone)
        else:
            raw=sys.stdin.read() if args.json_file=='-' else Path(args.json_file).read_text(encoding='utf-8-sig')
            req=json.loads(raw,object_pairs_hook=no_duplicates)
            result=score(req) if args.command=='score' else review(req)
    except (ValueError,OSError,TypeError,OverflowError,KeyError,ZoneInfoNotFoundError,AttributeError) as exc:
        print(json.dumps({'error':str(exc)},ensure_ascii=False),file=sys.stderr)
        return 2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
