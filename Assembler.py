import sys

def fread(x):
    file=open(x,"r")
    cl=list(file.readlines())
    lno=1
    cno={}
    if cl[-1][-1]!="n":
        cl[-1]=cl[-1]+"\n"
    for line in cl:
        if line=="\n":
            continue
        cno[lno]=line[0:-1].strip()
        lno+=1
    lno-=1
    while cno[lno]=="":
        del cno[lno]
        lno-=1
    return cno,lno

def BType(a):
    l=["beq ","bne ","bge ","bgeu","blt ","bltu"]
    if a[0:4] in l:
        return True
    return False

def JType(a):
    return a[0:3]=="jal"

def llcf(x):
    cno,lno=fread(x)
    lla={}
    for i in range(1,lno+1):
        line=cno[i]
        c=line.find(":")
        if c!=-1:
            label=line[:c].strip()
            lla[label]=i
    for i in range(1,lno+1):
        line=cno[i]
        start=line.find(":") + 1 if ":" in line else 0
        inn=line[start:].strip()
        if BType(inn) or JType(inn):
            pts=inn.split(',')
            label=pts[-1].strip()
            if (label.isdigit()) or (label[0]=="-" and label[1:].isdigit()):
                continue
            if label in lla:
                tl=lla[label]
                diff=4*(tl-i)
                j=line.rfind(label)
                cno[i]=line[:j]+str(diff)
            else:
                return f"LabelError: Label {label} Not Found, Line: {i}"
    return cno

def llr(x):
    llc=llcf(x)
    for k,v in llc.items():
        a=v.find(":")+1
        if v[a]==" ":
            a=a+1
            llc[k]=v[a:]
        else:
            llc[k]=v[a:]
    return llc

def comp2(x,n):
    num=int(x)
    if (num>((2**(n-1))-1) or num<-(2**(n-1))):
        return "ERROR"
    else:
        if num>=0:
            y=""
            tnum=num
            while tnum!=0:
                y=str(tnum%2)+y
                tnum=tnum//2
            y=(n-len(y))*"0"+y
            return y
        else:
            y=""
            tnum=(num*(-1))-1
            while tnum!=0:
                y=str(tnum%2)+y
                tnum=tnum//2
            y=str(int(n*"1")-int(y))
            y=(n-len(y))*"0"+y
            return y            

def main(x,y):
    if x=="":
        return ""
    T={ "R":["add","sub","sll","slt","sltu","xor","srl","or","and"],
        "I":[ "lw","addi","sltiu","jalr"], 
        "S":["sw"], 
        "B":["beq","bne","blt","bge","bltu","bgeu"], 
        "U":["lui","auipc"], 
        "J":["jal"],
        "bonus":["mul","rst","halt","rvrs"]}
    R={ "zero":"00000",
        "ra":"00001",
        "sp":"00010",
        "gp":"00011", 
        "tp":"00100",
        "t0":"00101",
        "t1":"00110",
        "t2":"00111",
        "s0":"01000", 
        "fp":"01000", 
        "s1":"01001",
        "a0":"01010", 
        "a1":"01011", 
        "a2":"01100", 
        "a3":"01101", 
        "a4":"01110",
        "a5":"01111", 
        "a6":"10000", 
        "a7":"10001", 
        "s2":"10010", 
        "s3":"10011", 
        "s4":"10100", 
        "s5":"10101", 
        "s6":"10110", 
        "s7":"10111", 
        "s8":"11000", 
        "s9":"11001", 
        "s10":"11010", 
        "s11":"11011", 
        "t3":"11100", 
        "t4":"11101", 
        "t5":"11110", 
        "t6":"11111"}
    if x=="halt":
        return "00000000000000000000000000000000"
    if x=="rst":
        return "10000000000000000000000000000000"

    I=x.split(" ")[0]
    try:
        vl=x.split(" ")[1].split(",")
    except:
        return (f"InstructionError: Instruction {I} Not Defined, Line: {y}")
    var=["r1","r2","r3","immediate value"] 
    ind=True 
    for i in T:
        for j in T[i]:
            if j==I:
                IT=i
                ind=False
                break
    if ind:
        return (f"InstructionError: Instruction {I} Not Defined, Line: {y}")
    if I not in ["lw","sw","lui","auipc","jal","rvrs"]:
        if len(vl)!=3:
            return (f"InstructionSyntaxError: Wrong Syntax For Instruction {I}, Line: {y}")
        if IT in ["B","I"]:
            for i in range(0,2):
                var[i]=vl[i]
                if vl[i] not in R:
                    return (f"RegisterError: {vl[i]} Invalid Register, Line: {y}")
            try:
                if IT=="B":
                    imm=comp2(vl[2],13)
                    if imm=="ERROR":
                        return (f"ImmediateError: {vl[2]} Invalid Immediate Value, Line: {y}")
                else:
                    imm=comp2(vl[2],12)
                    if imm=="ERROR":
                        return (f"ImmediateError: {vl[2]} Invalid Immediate Value, Line: {y}")
                var[3]=imm
            except ValueError:
                return (f"ImmediateError: {vl[2]} Invalid Immediate Value, Line: {y}")

        else: 
            for i in range(0,3):
                var[i]=vl[i]
                if vl[i] not in R:
                    return (f"RegisterError: {vl[i]} Invalid Register, Line: {y}")                    
    else:
        if len(vl)!=2:
            return (f"InstructionSyntaxError: Wrong Syntax For Instruction {I}, Line: {y}")
        if I in ["lw","sw"]:
            imm=vl[1].split("(")[0]
            sr=(vl[1].split("(")[1])[0:-1]
            if (vl[0] not in R):
                return (f"RegisterError: {vl[0]} Invalid Register, Line: {y}")
            if (sr not in R):
                return (f"RegisterError: {sr} Invalid Register, Line: {y}")
            try:
                imm=comp2(imm,12)
                if imm=="ERROR":
                    return (f"ImmediateError: {imm} Invalid Immediate Value, Line: {y}")
            except ValueError:
                return (f"ImmediateError: {imm} Invalid Immediate Value, Line: {y}")
            var[0]=vl[0]
            var[1]=sr
            var[3]=imm
        else:
            if (vl[0] not in R):
                return (f"RegisterError: {vl[0]} Invalid Register, Line: {y}")
            if I=="rvrs":
                var[1]=vl[1]
            else:
                try:
                    if IT=="J":
                        imm=comp2(vl[1],21)
                        if imm=="ERROR":
                            return (f"ImmediateError: {vl[1]} Invalid Immediate Value, Line: {y}")
                    else:
                        imm=comp2(vl[1],32)
                        if imm=="ERROR":
                            return (f"ImmediateError: {vl[1]} Invalid Immediate Value, Line: {y}")
                    var[3]=imm
                except:
                    return (f"ImmediateError: {imm} Invalid Immediate Value, Line: {y}")
            var[0]=vl[0] 
    
    if IT=="R":        
        if  I=="sub":
            f7="0100000"
        else:
            f7="0000000"
        oc="0110011"
        f3d={"add":"000",
             "sub":"000",
             "sll":"001",
             "slt":"010",
             "sltu":"011",
             "xor":"100", 
             "srl":"101", 
             "or":"110",
             "and":"111"}
        f3=f3d[I]
        a=f7+R[var[2]]+R[var[1]]+f3+R[var[0]]+oc
        return a
    if IT=="I":        
        if I=="lw":
            oc="0000011"
        elif I=="jalr":
            oc="1100111"
        else:
            oc="0010011"
        if I=="lw":
            f3="010"
        elif I=="sltiu":
            f3="011"
        else:
            f3="000"        
        a=var[3]+R[var[1]]+f3+R[var[0]]+oc
        return a
    if IT=="S":
        oc="0100011"
        f3="010"
        a=var[3][:7]+R[var[0]]+R[var[1]]+f3+var[3][-5:]+oc
        return a
    if IT=="B":
        oc="1100011"
        f3d={"beq":"000",
             "bne":"001",
             "blt":"100",
             "bge":"101",
             "bltu":"110",
             "bgeu":"111"}
        f3=f3d[I]
        a=var[3][0]+var[3][2:8]+R[var[1]]+R[var[0]]+f3+var[3][8:12]+var[3][1]+oc
        return a        
    if IT=="U":
        if I=="lui":
            oc="0110111"
        else:
            oc="0010111"
        a=var[3][:20]+R[var[0]]+oc
        return a
    if IT=="J":
        oc="1101111"
        b=var[3][0]+var[3][10:20]+var[3][9]+var[3][1:9]
        a=b+R[var[0]]+oc
        return a
    if "mul" in x:
        return "1000000"+R[var[2]]+R[var[1]]+"111"+R[var[0]]+"0000000"
    if "rvrs" in x:
        return "000000000000"+R[var[1]]+"111"+R[var[0]]+"0000000"

cnt=1
inp=str(sys.argv[1])
out=str(sys.argv[2])
lc=llr(inp)
llc1=[]
while cnt in lc:
    llc1=llc1+[lc[cnt]]
    cnt+=1
error=""
if "beq zero,zero,0" in llc1:
    if llc1[-1]!="beq zero,zero,0":
        y=llc1.index("beq zero,zero,0")+1
        error=f"LastLineError: Virtual Halt Not Last Line, Line: {y} "
else:
    error="VirtualHaltError: Virtual Halt Not Present"
final=""
if error!="":
    final=error+" "
else:
    cnt=1
    for line in llc1:
        col=main(line,cnt)
        if "Error" in col:
            final=col+" "
            break
        cnt+=1
        if col=="":
            continue
        else:
            final=final+col+"\n"
final=final[:-1]
file=open(out,"w")
file.write(final)
file.close()