# contacts entre pièces par pose, avec ou sans chute : python chocs2.py pol v type h npose
import sys,film
f,v,ty,h,n=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
L,s,d,F=film.rejoue(f,v,ty=ty,h=h); print('fin',d,'durée',len(L)*.002,'s'); import chocs; chocs.verifie(f,v,npose=n,ty=ty,h=h)
