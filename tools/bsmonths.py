"""Meses mostrados tras elegir la fecha (0x6EE4A, tabla en 0x6EE2E, fin [ff07]).
El juego se cuelga si cambian las longitudes: se escriben abreviaturas rellenas a la longitud inglesa."""
import struct
START = 0x6ee4a
EN = ['JANUARY','FEBRUARY','MARCH','APRIL','MAY','JUNE','JULY','AUGUST','SEPTEMBER','OCTOBER','NOVEMBER','DECEMBER']
ES = ['ENE','FEB','MAR','ABR','MAY','JUN','JUL','AGO','SEP','OCT','NOV','DIC']
def patch(d, encode):
    p = START
    for en, es in zip(EN, ES):
        ws = encode(es) + [0]*(len(en) - len(es))
        for k, w in enumerate(ws): struct.pack_into('<H', d, p + 2*k, w)
        assert struct.unpack_from('<H', d, p + 2*len(en))[0] == 0xff07
        p += 2*len(en) + 2
