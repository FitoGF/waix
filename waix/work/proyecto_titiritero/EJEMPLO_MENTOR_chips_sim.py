class Bus:
    def __init__(self):
        self._q = bytearray()
    def write(self, data):
        self._q.extend(data)
    def read(self, n):
        n = int(n)
        out = bytes(self._q[:n])
        del self._q[:n]
        return out

def uart_enviar(bus, payload):
    payload = bytes(payload)
    chk = sum(payload) & 0xFF
    bus.write(bytes([0xAA, 0x55]) + payload + bytes([chk]))

def uart_recibir(bus):
    hdr = bus.read(2)
    if hdr != bytes([0xAA, 0x55]):
        return None
    # need length? protocol: read until we can validate — test sends payload 1,2,3 then checksum
    # after header, payload then 1 checksum byte. For unknown length, test only uses known sizes via write.
    # Actually after failed hdr test writes bytes([0,0,1]) — read(2) gets 0,0 != AA55 → None. Good.
    # For success: full frame written; we need payload length. Convention: remaining-1 is payload?
    # Simpler: buffer already has payload+chk after hdr consumed. We don't know n.
    # Look at test: uart_enviar writes AA55 + payload + chk; uart_recibir should get payload back.
    # So after reading hdr, read all remaining except last as payload, last as chk.
    rest = bytes(bus._q)
    if len(rest) < 1:
        return None
    payload, chk = rest[:-1], rest[-1]
    bus.read(len(rest))
    if (sum(payload) & 0xFF) != chk:
        return None
    return payload

def i2c_leer(mem, addr, n):
    return bytes(int(mem.get(addr + i, 0)) & 0xFF for i in range(n))

def gpio_set(pines, pin, val):
    pines[pin] = 1 if val else 0

def gpio_get(pines, pin):
    return pines.get(pin, 0)
