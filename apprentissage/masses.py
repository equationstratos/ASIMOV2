import examen,sys
for f,V in((sys.argv[1],(.5,1.2,1.5)),(sys.argv[2],(1.6,2.5,3.1))):
    for v in V:
        for m in(57,72): print(m,'kg',end=' : '); examen.examen(f,v,n=40,sec=10,rand=0,ms=m/65)
