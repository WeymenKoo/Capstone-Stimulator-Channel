"""Pass 3 intent: one ISO_ENABLE for all four channels; U19 A-C unused; J4 becomes 1x15."""
from kb import *
I2='/[2] Interface - FPGA J3 & SPI Isolator/'
J4N=['ISO_MISO','ISO_CS_DAC','ISO_LDAC','ISO_CS_ADC','ISO_FAULT_N','ISO_SCLK','ISO_MOSI','ISO_ENABLE','ISO_CLR','ISO_CS_ADC_B','ISO_CONVST','ISO_ADC_RST','ISO_BUSY','ISO_EN2','ISO_GND']
def apply(p2n):
    out={}
    for (r,p),n in p2n.items():
        if r=='J4': continue
        if n in('/ISO_EN_CH1','/ISO_EN_CH2','/ISO_EN_CH3','/ISO_EN_CH4'):
            n='unconnected-(%s-%s)'%(r,p) if r=='U19' else '/ISO_ENABLE'
        elif n==I2+'EN_CH1': n=I2+'ENABLE'
        elif n in(I2+'EN_CH2',I2+'EN_CH3',I2+'EN_CH4'):
            n='GND' if r=='U19' else 'unconnected-(%s-%s)'%(r,p)
        out[(r,p)]=n
    full={'ISO_EN2':I2+'ISO_EN2','ISO_GND':'ISO_GND'}
    for i,n in enumerate(J4N): out[('J4',str(i+1))]=full.get(n,'/'+n)
    return out
def netfn3(path):
    p2n=apply(load_nets(path))
    def net(ref,pin): return short(p2n[(ref,str(pin))])
    return net,p2n
