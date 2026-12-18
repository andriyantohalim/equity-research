"""Plan missing research from observed evidence; never fetch data or approve publication."""
import argparse
from datetime import date

CORE = {
    'company': 'Verify issuer, common-share listing, currency and fiscal calendar.',
    'fundamental': 'Collect five annual statements and recent standalone quarters; reconcile GAAP and units.',
    'financial_health': 'Collect retained earnings, debt, receivables, depreciation and offering evidence.',
    'business': 'Document products, segments, customers and cash-generation drivers.',
    'industry': 'Collect relevant demand, capacity and pricing evidence; separate forecasts from actuals.',
    'competitive': 'Select meaningful peers with matching definitions; explain exclusions.',
    'technical': 'Obtain at least 252 sessions plus warm-up, and verify corporate actions and adjustment basis.',
    'dividend': 'Verify distributions and payout policy, or sourced non-payer status.',
    'valuation': 'Verify current shares, market EV bridge, scenario drivers and assumptions.',
    'news': 'Review material primary events and confirmed future dates.',
    'sentiment': 'Separate management tone, revisions, positioning and retail evidence; unknown is not neutral.',
    'macro': 'Document material exposures with current official releases; empirical work is optional.',
    'risk': 'Record material mechanisms, contrary evidence and monitoring conditions.',
}
DATASETS = {'fundamental': 'financials', 'technical': 'prices', 'dividend': 'dividends',
            'valuation': 'valuation', 'competitive': 'competitive', 'news': 'news',
            'sentiment': 'sentiment', 'macro': 'macro'}
SKILLS = {'fundamental':'fundamental-analysis','financial_health':'equity-financial-health-analysis',
          'business':'business-analysis','industry':'equity-industry-analysis',
          'competitive':'equity-competitive-analysis','technical':'technical-analysis',
          'dividend':'equity-dividend-analysis','valuation':'equity-valuation',
          'news':'equity-news-analysis','sentiment':'equity-sentiment-analysis',
          'macro':'macroeconomic-analysis','risk':'equity-risk-analysis'}

def assess(d):
    from report_model import section_id
    from thesis import fingerprint
    from research import validate
    validation=validate(d)
    if validation['errors']:
        raise ValueError('Invalid snapshot; resolve structural errors before planning research')
    coverage=d.get('investment_thesis',{}).get('coverage',{})
    available=d.get('data_availability',{}).get('datasets',{})
    sections={section_id(s):s for s in d.get('sections',[]) if s.get('claims')}
    annual=[r for r in d.get('financials',[]) if r['period_type']=='annual']
    quarter=[r for r in d.get('financials',[]) if r['period_type']=='quarter']
    rows=[]
    for key,task in CORE.items():
        record=available.get(DATASETS.get(key,key),{})
        attempts=record.get('attempts',[])
        covered=coverage.get(SKILLS.get(key,''),{})
        gaps=[]
        if key not in sections or not any(x.get('source_ids') for x in sections[key].get('claims',[])):gaps.append('No source-linked findings supplied.')
        if key=='fundamental':
            if len(annual)<5:gaps.append(f'{len(annual)}/5 annual periods collected.')
            if len(quarter)<8:gaps.append(f'{len(quarter)}/8 recent standalone quarters collected.')
            if any(r.get(m) is None for r in annual[-5:]+quarter[-8:] for m in ('revenue','gross_profit','operating_income','net_income','cfo','capex','assets','liabilities','equity','cash','debt','diluted_shares')):
                gaps.append('Requested core financial observations missing.')
            if quarter and (date.fromisoformat(d['as_of'])-date.fromisoformat(max(r['period_end'] for r in quarter))).days>200:
                gaps.append('Latest supplied quarter is over 200 days old; check for a newer filing.')
        if key=='technical' and len(d.get('prices',[]))<504:
            gaps.append(f"{len(d.get('prices',[]))}/504 price sessions including indicator warm-up.")
        if key=='technical' and d.get('prices') and (date.fromisoformat(d['as_of'])-date.fromisoformat(d['prices'][-1]['date'])).days>4:
            gaps.append('Reference price is over four calendar days old; verify the latest completed session.')
        if key=='competitive':
            from competitive_metrics import calculate
            if calculate(d)['status']!='available':gaps.append('No comparable quantitative peer group with subject and at least three peers.')
        if key=='dividend' and not d.get('dividend_analysis'):
            gaps.append('No structured distribution evidence; verify applicability.')
        if key=='valuation' and not d.get('market_valuation'):
            gaps.append('Synchronized current shares and observed market-EV inputs missing.')
        if key=='valuation' and not {'bear','base','bull'}<={v['name'].lower() for v in d.get('valuation',[])}:
            gaps.append('Three distinct bear, base and bull scenarios have not been supplied.')
        if covered.get('status') in ('partial','blocked'):
            gaps.append(covered['summary'])
        if record.get('status') in ('stale','conflicting','unverified','partial','missing','access_denied','subscription_required','provider_error','not_disclosed'):
            gaps.append(record.get('reason') or record['status'])
        status='covered'
        if gaps:
            status='insufficient_evidence' if key in sections or attempts else 'not_attempted'
            if attempts and all(a['outcome']!='success' for a in attempts):status='access_failed'
        # Not applicable is an evidenced applicability finding, never a missing-data fallback.
        if covered.get('status')=='not_material' and covered.get('source_ids'):
            status='not_applicable'
        level=0 if status=='not_attempted' else 1 if key not in sections else 2
        if status=='covered' and key in ('fundamental','technical','competitive','valuation','dividend'):level=3
        rows.append(dict(section=key,status=status,evidence_level=level,gaps=list(dict.fromkeys(gaps)),
                         next_action=task if gaps else 'Retain source links and review freshness.',
                         attempts=attempts,reason=record.get('reason'),
                         source_ids=covered.get('source_ids',[])))
    essentials={'company','fundamental','business','industry','competitive','technical','valuation','risk'}
    brief=any(r['section'] in essentials and r['status'] not in ('covered','not_applicable') for r in rows)
    # Separate practical reader readiness from publication approval and legacy layout names.
    factual_claims=any(claim.get('kind')=='fact' and claim.get('source_ids')
                       for section in d.get('sections',[]) for claim in section.get('claims',[]))
    factual_claims=factual_claims or any(claim.get('kind')=='fact' and claim.get('source_ids')
                       for claim in d.get('executive_summary',[]))
    reported_metrics=any(any(row.get(metric) is not None for metric in
                         ('revenue','net_income','assets','cfo','operating_income'))
                         for row in d.get('financials',[]))
    has_facts=bool(factual_claims or reported_metrics or d.get('prices'))
    readiness='insufficient_evidence' if not has_facts else ('limited_brief' if brief else 'complete_candidate')
    last=d.get('prices',[])[-1]['date'] if d.get('prices') else None
    return dict(version=1,snapshot_fingerprint=fingerprint(d),rating='NO_RATING',
        suggested_report='brief' if brief or not has_facts else 'standard',sections=rows,
        readiness=readiness,essential_gaps=[r['section'] for r in rows if r['section'] in essentials and r['status'] not in ('covered','not_applicable')],
        delivery_action={'insufficient_evidence':'explain_blocker_and_required_data','limited_brief':'deliver_supported_factual_findings_only','complete_candidate':'review_sources_and_apply_publication_gate'}[readiness],
        dimensions=dict(research_coverage='partial' if any(r['gaps'] for r in rows) else 'covered',
            structural_validation=validation['status'],
            market_data=dict(last_observation=last,age_calendar_days=(date.fromisoformat(d['as_of'])-date.fromisoformat(last)).days if last else None,session_and_actions='requires external verification'),
            independent_review='not_established_by_completion_check'),
        fallback_policy=['Prefer original filings and issuer releases, then authorized structured data.',
            'Use reputable secondary evidence only with explicit provenance and basis.',
            'Log actual attempts; do not retry denied access or bypass licensing.',
            'Never replace unavailable observations with zero or invent a missing forecast.'],
        limitations=['Planning only: no provider calls, source verification, completeness certification or publication approval.',
            'A populated section is not proof of sufficient evidence; host review must check original sources.'])

def main():
    from research import read,write
    from audit import reject_overwrite
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();reject_overwrite(a.out,a.input);write(a.out,assess(read(a.input)))
    return 0

if __name__=='__main__':raise SystemExit(main())
