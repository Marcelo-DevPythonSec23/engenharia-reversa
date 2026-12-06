import struct, sys, zipfile

def read_pool(data, off):
    _, hs, size, cnt, sty, flags, sstart, stystart = struct.unpack('<HHIIIIII', data[off:off+28])
    offs = list(struct.unpack('<%dI' % cnt, data[off+28:off+28+4*cnt]))
    utf8 = bool(flags & (1<<8))
    out=[]
    for o in offs:
        p = off + sstart + o
        try:
            if utf8:
                l = data[p]; p+=1
                if l & 0x80: l = ((l & 0x7f)<<8) | data[p]; p+=1
                p+=1  # segundo byte de tamanho (utf16 length)
                s = data[p:p+l].decode('utf-8','replace')
            else:
                l = struct.unpack('<H', data[p:p+2])[0]; p+=2
                if l & 0x8000: l = ((l & 0x7fff)<<16) | struct.unpack('<H', data[p:p+2])[0]; p+=2
                s = data[p:p+2*l].decode('utf-16-le','replace')
        except Exception:
            s=''
        out.append(s)
    return out

def parse(axml):
    pos=0; pool=[]; tags=[]
    while pos < len(axml)-8:
        t, hs, size = struct.unpack('<HHI', axml[pos:pos+8])
        if size < 8: break
        if t==0x0003:  # cabecalho do arquivo: avanca so o headerSize
            pos += hs if hs>=8 else 8
            continue
        body = axml[pos:pos+size]
        if t==0x0001:
            pool = read_pool(axml,pos)
        elif t==0x0102:
            nameidx, = struct.unpack('<I', body[20:24])
            astart, asize, acount = struct.unpack('<HHH', body[24:30])
            name = pool[nameidx] if nameidx < len(pool) else '?'
            attrs=[]
            for i in range(acount):
                a = 16 + astart + i*asize
                if a+20 > len(body): break
                an = struct.unpack('<I', body[a+4:a+8])[0]
                dt = body[a+15]
                dv = struct.unpack('<I', body[a+16:a+20])[0] if a+20<=len(body) else 0
                aname = pool[an] if an < len(pool) else '?'
                if dt==0x03: val = pool[dv] if dv < len(pool) else ''
                elif dt==0x12: val = bool(dv)
                else: val = dv
                attrs.append((aname, val, dt))
            tags.append(('start', name, attrs))
        elif t==0x0103:
            tags.append(('end', None, None))
        pos += size
    return pool, tags

def analyze(apk):
    z=zipfile.ZipFile(apk)
    ax=z.read('AndroidManifest.xml')
    pool,tags=parse(ax)
    info={'package':None,'versionName':None,'versionCode':None,'minSdk':None,'targetSdk':None,'permissions':[],'components':[]}
    for kind,name,attrs in tags:
        if kind!='start': continue
        d=dict((a[0],a[1]) for a in attrs)
        if name=='manifest':
            info['package']=d.get('package'); info['versionName']=d.get('versionName'); info['versionCode']=d.get('versionCode')
        elif name=='uses-sdk':
            info['minSdk']=d.get('minSdkVersion'); info['targetSdk']=d.get('targetSdkVersion')
        elif name=='uses-permission':
            info['permissions'].append(d.get('name'))
        elif name in ('activity','service','receiver','provider') and d.get('name'):
            info['components'].append((name, d['name']))
    info['permissions']=sorted(set(p for p in info['permissions'] if p))
    return info, len(pool)

for apk in sys.argv[1:]:
    r,n=analyze(apk)
    print('=====', apk.split('/')[-1], '=====')
    for k in ('package','versionName','versionCode','minSdk','targetSdk'): print(k,':',r[k])
    print('n_strings_pool:', n)
    print('permissions:', r['permissions'])
    print('componentes:', len(r['components']))
    for c in r['components'][:10]: print('   ', c[0], c[1])
    print()
