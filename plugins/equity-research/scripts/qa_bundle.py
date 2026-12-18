"""Local diagnostics only; no automatic feedback transmission or source certification."""
import argparse
from pathlib import Path
from research import read,write
from report_inspection import inspect
from report_scoring import template,evaluate
from guardrail_engine import digest
from beta_feedback import summarize

def collect(snapshot,directory,required,review=None):
    inspection=inspect(snapshot,directory,required=required)
    quality=evaluate(inspection,review) if review is not None else template(inspection)
    return {'version':1,'inspection':inspection,'quality_review':quality,
            'independent_review_recorded':review is not None,'receipt_sha256':digest(inspection),
            'scope':'Local diagnostic. No automatic submission, factual certification or approval.'}

def feedback(record):
    summary=summarize(record)
    # Deliberately omit raw reports, names, URLs, prompts and source data.
    return {'revision':summary['revision'],'archive_sha256':summary['archive_sha256'],
            'unresolved_by_severity':summary['unresolved_by_severity'],
            'cases':[{'id':x['id'],'area':x['area'],'severity':x['severity'],'state':x['state']}
                     for x in record['issues'] if x['state']!='resolved'],
            'next_action':'Human review; reproduce with sanitized fixture; approve any issue submission separately.',
            'submission':'not_sent'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True);p.add_argument('--directory',required=True)
    p.add_argument('--formats',nargs='+',default=['pdf','xlsx','docx','pptx','html'])
    p.add_argument('--review');p.add_argument('--out',required=True)
    a=p.parse_args()
    out=Path(a.out).resolve()
    if out.exists() or out.is_relative_to(Path(a.directory).resolve()):raise ValueError('New external receipt required')
    write(out,collect(read(a.input),a.directory,set(a.formats),read(a.review) if a.review else None))

if __name__=='__main__':main()
