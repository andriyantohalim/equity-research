"""Stable document metadata and OOXML containers within a pinned environment.

Do not rewrite actual execution receipts or source retrieval timestamps.
"""
from datetime import datetime,timezone
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import tempfile

# Deliberate document metadata epoch, not the actual execution date.
EPOCH=datetime(2000,1,1,tzinfo=timezone.utc)

def office_properties(document):
    p=document.core_properties
    p.created=EPOCH;p.modified=EPOCH
    p.last_modified_by="Equity Research"
    p.revision=1

def workbook_properties(workbook):
    workbook.set_properties({"created":EPOCH.replace(tzinfo=None),"author":"Equity Research"})

def normalize_ooxml(path):
    """Repack generated (not externally supplied) OOXML with stable member metadata."""
    path=Path(path)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        target=Path(tmp)/path.name
        with ZipFile(path) as source,ZipFile(target,"x",compression=ZIP_DEFLATED,compresslevel=9) as dest:
            entries=source.infolist()
            if len({x.filename for x in entries})!=len(entries):raise ValueError("Duplicate OOXML member")
            for entry in sorted(entries,key=lambda x:x.filename):
                info=ZipInfo(entry.filename,(2000,1,1,0,0,0))
                info.create_system=3;info.external_attr=0o100644<<16
                dest.writestr(info,source.read(entry),compress_type=ZIP_DEFLATED,compresslevel=9)
        target.replace(path)
