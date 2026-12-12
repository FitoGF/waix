class CPU:
    def __init__(self):
        self.A = 0
        self.B = 0
        self.memoria = {}
        self.pc = 0
        self.salida = []

    def load(self, addr):
        self.A = self.memoria.get(addr, 0)

    def store(self, addr):
        self.memoria[addr] = self.A

    def add(self):
        self.A = self.A + self.B

    def mov_ab(self):
        self.B = self.A

    def jmp(self, addr):
        self.pc = addr

    def out(self):
        self.salida.append(self.A)

    def ejecutar(self, prog):
        self.pc = 0
        self.salida = []
        pasos = 0
        while pasos < 200 and self.pc < len(prog):
            instr = prog[self.pc]
            op = instr[0]
            if op == "LOAD":
                self.load(instr[1])
                self.pc += 1
            elif op == "STORE":
                self.store(instr[1])
                self.pc += 1
            elif op == "ADD":
                self.add()
                self.pc += 1
            elif op == "MOV_AB":
                self.mov_ab()
                self.pc += 1
            elif op == "JMP":
                self.jmp(instr[1])
            elif op == "OUT":
                self.out()
                self.pc += 1
            elif op == "HALT":
                break
            else:
                self.pc += 1
            pasos += 1
