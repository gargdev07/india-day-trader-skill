import datetime as dt
import json

import pytest

from india_quant import calendar as cal
from india_quant.broker import journal as J
from india_quant.broker.kotak import protocol as P
from india_quant.intraday import fixtures as FX
from india_quant.intraday.runtime import load_intraday_config
from india_quant.intraday.ticks import ExchangeClock, TickValidator, normalize
from india_quant.intraday.quote_provenance import verify_opening_quotes
from india_quant.live.target_shadow import journal_manifest
from india_quant.live.readiness import verify_source_files


def test_real_frame_reconstruction_rejects_normalized_price_or_omission(tmp_path):
    day=FX.DAY;raw=tmp_path/'raw';norm=tmp_path/'norm'/str(day);norm.mkdir(parents=True)
    when=FX.at(9,15,2);ns=int(when.timestamp()*1e9)
    w=J.JournalWriter(raw,day,clock_ns=lambda:ns)
    w.path.with_suffix('.meta.json').write_text(json.dumps({'instruments':[{'key':'nse_cm|90001','symbol':'TESTCO'}]}))
    w.write(J.TEXT,ns-1000000000,{'type':'auth_ok','dividers':{'1':100}})
    packet=FX.touch(90001,int(when.timestamp()),100,1000,99.95,100.05,100,100)
    seq=w.write(J.BINARY,ns,packet);w.close()
    cfg=load_intraday_config();ticks,_=P.decode_frame(packet,{1:100},ns,{})
    n=normalize(ticks[0],ns,'TESTCO',ExchangeClock.from_config(cfg),{'file':w.path.name,'line':seq,'packet':0})
    TickValidator(cfg['ticks']['max_lag_seconds'],cfg['ticks']['future_tolerance_seconds']).check(n)
    path=norm/w.path.name;row=n.to_dict();path.write_text(json.dumps(row)+'\n')
    assert verify_opening_quotes(day,[path],raw)==1
    files=journal_manifest(day,[path],raw)
    verify_source_files(str(day),files,tmp_path/'norm',raw,opening_count=1)
    row['ltp']+=1;path.write_text(json.dumps(row)+'\n')
    # Even re-hashing the changed normalized file must not make the quote qualify.
    with pytest.raises(ValueError,match='opening quote mismatch'):
        verify_opening_quotes(day,[path],raw)
    path.write_text('')
    with pytest.raises(ValueError,match='opening quote mismatch'):
        verify_opening_quotes(day,[path],raw)
