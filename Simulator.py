import sys

class RISCVSimulator:
    def __init__(self):
        # Initialize registers (x0-x31), x0 is hardwired to 0
        self.registers = [0] * 32
        self.registers[0] = 0
        self.registers[2] = 0x17C 

        # Initialize memory
        self.program_memory = [0] * 64   
        self.stack_memory = [0] * 32     
        self.data_memory = [0] * 32      

        # Program counter
        self.pc = 0
        self.halted = False
        self.output_buffer = []

    def load_program(self, binary_file):
        try:
            with open(binary_file, 'r') as f:
                for i, line in enumerate(f):
                    if i >= 64: break
                    line = line.strip()
                    if len(line) == 32 and all(c in '01' for c in line):
                        self.program_memory[i] = int(line, 2)
            return True
        except:
            return False

    def sign_extend(self, value, bits):
        sign_bit = 1 << (bits - 1)
        return (value & (sign_bit - 1)) - (value & sign_bit)

    def execute_instruction(self, instruction):
        if self.halted: return

        opcode = instruction & 0x7F
        original_pc = self.pc
        next_pc = self.pc + 4

        try:
            # R-type instructions
            if opcode == 0b0110011:
                funct3 = (instruction >> 12) & 0x7
                funct7 = (instruction >> 25) & 0x7F
                rd = (instruction >> 7) & 0x1F
                rs1 = (instruction >> 15) & 0x1F
                rs2 = (instruction >> 20) & 0x1F

                if funct3 == 0b000:  # ADD/SUB
                    if funct7 == 0b0000000:
                        self.registers[rd] = self.registers[rs1] + self.registers[rs2]
                    elif funct7 == 0b0100000:
                        self.registers[rd] = self.registers[rs1] - self.registers[rs2]
                elif funct3 == 0b010:  # SLT
                    self.registers[rd] = int(self.registers[rs1] < self.registers[rs2])
                elif funct3 == 0b101:  # SRL
                    self.registers[rd] = self.registers[rs1] >> (self.registers[rs2] & 0x1F)
                elif funct3 == 0b110:  # OR
                    self.registers[rd] = self.registers[rs1] | self.registers[rs2]
                elif funct3 == 0b111:  # AND
                    self.registers[rd] = self.registers[rs1] & self.registers[rs2]

            # I-type instructions
            elif opcode == 0b0010011:  # ADDI
                imm = self.sign_extend((instruction >> 20) & 0xFFF, 12)
                rd = (instruction >> 7) & 0x1F
                rs1 = (instruction >> 15) & 0x1F
                self.registers[rd] = self.registers[rs1] + imm

            elif opcode == 0b0000011:  # LW
                imm = self.sign_extend((instruction >> 20) & 0xFFF, 12)
                rd = (instruction >> 7) & 0x1F
                rs1 = (instruction >> 15) & 0x1F
                addr = (self.registers[rs1] + imm) & 0xFFFFFFFF

                if addr % 4 == 0:
                    if 0x00000000 <= addr <= 0x000000FC:
                        self.registers[rd] = self.program_memory[addr // 4]
                    elif 0x00000100 <= addr <= 0x0000017C:
                        self.registers[rd] = self.stack_memory[(addr - 0x100) // 4]
                    elif 0x00010000 <= addr <= 0x0001007C:
                        self.registers[rd] = self.data_memory[(addr - 0x10000) // 4]

            elif opcode == 0b1100111:  # JALR
                imm = self.sign_extend((instruction >> 20) & 0xFFF, 12)
                rd = (instruction >> 7) & 0x1F
                rs1 = (instruction >> 15) & 0x1F
                if rd != 0:
                    self.registers[rd] = (original_pc + 4) & 0xFFFFFFFF
                next_pc = (self.registers[rs1] + imm) & ~1

            # S-type instructions
            elif opcode == 0b0100011:  # SW
                imm = self.sign_extend(((instruction >> 25) & 0x7F) << 5 | ((instruction >> 7) & 0x1F), 12)
                rs1 = (instruction >> 15) & 0x1F
                rs2 = (instruction >> 20) & 0x1F
                addr = (self.registers[rs1] + imm) & 0xFFFFFFFF

                if addr % 4 == 0:
                    if 0x00000100 <= addr <= 0x0000017C:
                        self.stack_memory[(addr - 0x100) // 4] = self.registers[rs2]
                    elif 0x00010000 <= addr <= 0x0001007C:
                        self.data_memory[(addr - 0x10000) // 4] = self.registers[rs2]

            # B-type instructions
            elif opcode == 0b1100011:
                imm = self.sign_extend(((instruction >> 31) & 0x1) << 12 |
                                     ((instruction >> 25) & 0x3F) << 5 |
                                     ((instruction >> 8) & 0xF) << 1 |
                                     ((instruction >> 7) & 0x1) << 11, 13)
                rs1 = (instruction >> 15) & 0x1F
                rs2 = (instruction >> 20) & 0x1F

                if (instruction >> 12) & 0x7 == 0 and rs1 == 0 and rs2 == 0 and imm == 0:
                    self.halted = True
                    next_pc = original_pc
                elif (instruction >> 12) & 0x7 == 0:  # BEQ
                    if self.registers[rs1] == self.registers[rs2]:
                        next_pc = original_pc + imm
                elif (instruction >> 12) & 0x7 == 1:  # BNE
                    if self.registers[rs1] != self.registers[rs2]:
                        next_pc = original_pc + imm
                elif (instruction >> 12) & 0x7 == 4:  # BLT
                    if self.registers[rs1] < self.registers[rs2]:
                        next_pc = original_pc + imm

            # J-type instructions
            elif opcode == 0b1101111:  # JAL
                imm = self.sign_extend(((instruction >> 31) & 0x1) << 20 |
                                     ((instruction >> 12) & 0xFF) << 12 |
                                     ((instruction >> 20) & 0x1) << 11 |
                                     ((instruction >> 21) & 0x3FF) << 1, 21)
                rd = (instruction >> 7) & 0x1F
                if rd != 0:
                    self.registers[rd] = (original_pc + 4) & 0xFFFFFFFF
                next_pc = original_pc + imm

            if not self.halted:
                self.pc = next_pc & 0xFFFFFFFF

        except Exception as e:
            print(f"Error At PC 0x{original_pc:08x}: {e}")
            self.halted = True
            self.pc = original_pc

    def run(self):
        while not self.halted and 0 <= (addr := self.pc // 4) < len(self.program_memory):
            self.execute_instruction(self.program_memory[addr])
            regs = []
            for r in self.registers:
                if r < 0:
                    # For register x30, two's complement representation
                    if len(regs) == 30:
                        regs.append(f"0b{r & 0xFFFFFFFF:032b}")
                    else:
                        regs.append(f"-0b{-r:031b}")
                else:
                    regs.append(f"0b{r:032b}")
            self.output_buffer.append(f"0b{self.pc:032b} " + " ".join(regs))
        
        for i in range(len(self.data_memory)):
            addr = 0x10000 + i*4
            addr_str = f"0x{addr:08X}".replace("X", "x")  
            addr_str = addr_str[:-8] + addr_str[-8:].replace('x', 'x')  
            addr_str = f"0x{addr:08X}"
            addr_str = f"0x{addr:08x}".upper().replace("0X", "0x")
            self.output_buffer.append(f"{addr_str}:0b{self.data_memory[i]:032b}")

    def save_output(self, filename):
        with open(filename, 'w') as f:
            f.write('\n'.join(self.output_buffer))

def main():
    if len(sys.argv) != 3:
        print("Usage: python simulator.py input.txt output.txt")
        sys.exit(1)

    sim = RISCVSimulator()
    if sim.load_program(sys.argv[1]):
        sim.run()
        sim.save_output(sys.argv[2])
    else:
        print("Error Loading Program")
        sys.exit(1)

if __name__ == "__main__":
    main()
