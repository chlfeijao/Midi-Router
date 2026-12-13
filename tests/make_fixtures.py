"""Gera os arquivos de teste: song.mid (2 trilhas, SysEx Roland JV, notas) e bank.syx (10 pacotes JV de 255 bytes)."""
import struct
def vlq(n):
    b=[n&127]; n>>=7
    while n: b.insert(0,(n&127)|128); n>>=7
    return bytes(b)
def trk(evs):
    d=b''.join(vlq(dt)+e for dt,e in evs)+b'\x00\xff\x2f\x00'
    return b'MTrk'+struct.pack('>I',len(d))+d
sx=bytes([0xF0,0x41,0x10,0x6A,0x12])+bytes(200)+bytes([0x00,0xF7])
t0=trk([(0,b'\xff\x51\x03\x07\xa1\x20'),(0,b'\xf0'+vlq(len(sx)-1)+sx[1:]),(0,b'\xc0\x05'),(0,b'\x90\x3c\x64'),(480,b'\x3c\x00'),(0,b'\x90\x40\x64'),(480,b'\x80\x40\x00'),(960,b'\xb0\x07\x50')])
t1=trk([(0,b'\xff\x03\x04Bass'),(240,b'\x91\x24\x70'),(480,b'\x81\x24\x00')])
open('song.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,2,480)+t0+t1)
open('bank.syx','wb').write(b''.join(bytes([0xF0,0x41,0x10,0x6A,0x12])+bytes([i])*248+bytes([0,0xF7]) for i in range(10)))
