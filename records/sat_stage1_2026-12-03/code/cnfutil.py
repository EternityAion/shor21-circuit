"""Minimal CNF helper: variables, AND, XOR, one-hot, DIMACS. No solver here."""
class Cnf:
    def __init__(self):
        self.n=0
        self.clauses=[]
        self._meta={}
    def var(self):
        self.n+=1
        return self.n
    def vars(self,k):
        return [self.var() for _ in range(k)]
    def add(self,*lits):
        if not lits:
            raise ValueError('empty clause (would be unsat by construction)')
        self.clauses.append(tuple(int(x) for x in lits))
    def taut_skip(self,*lits):
        s=set(lits)
        if any(-x in s for x in s):
            return
        self.add(*lits)
    def eq(self,a,b):
        # a <-> b
        self.add(-a,b); self.add(a,-b)
    def set_const(self,lit,val):
        self.add(lit if val else -lit)
    def AND(self,a,b):
        c=self.var()
        self.add(-a,-b,c); self.add(a,-c); self.add(b,-c)
        return c
    def AND3(self,a,b,c):
        d=self.var()
        self.add(-a,-b,-c,d); self.add(a,-d); self.add(b,-d); self.add(c,-d)
        return d
    def OR_many(self,lits):
        if not lits:
            z=self.var(); self.add(-z); return z  # const 0
        if len(lits)==1:
            return lits[0]
        o=self.var()
        self.add(*lits,-o)
        for x in lits:
            self.add(-x,o)
        return o
    def XOR2(self,a,b):
        c=self.var()
        # c = a XOR b
        self.add(a,b,-c); self.add(-a,-b,-c); self.add(-a,b,c); self.add(a,-b,c)
        return c
    def XOR_eq(self,lits,out):
        """Force XOR(lits) == out. lits may be empty (out must be 0)."""
        if not lits:
            self.add(-out); return
        acc=lits[0]
        for x in lits[1:]:
            acc=self.XOR2(acc,x)
        self.eq(acc,out)
    def XOR_eq_const(self,lits,bit):
        if bit:
            # XOR(lits)=1: equivalent to XOR_eq(lits, True) via a var set to 1
            o=self.var(); self.add(o); self.XOR_eq(lits,o)
        else:
            o=self.var(); self.add(-o); self.XOR_eq(lits,o)
    def onehot(self,vs):
        if not vs:
            raise ValueError('empty onehot')
        self.add(*vs)
        for i,a in enumerate(vs):
            for b in vs[i+1:]:
                self.add(-a,-b)
    def write_dimacs(self,path,comment=''):
        with open(path,'w') as f:
            if comment:
                for line in comment.splitlines():
                    f.write('c '+line+'\n')
            f.write(f'p cnf {self.n} {len(self.clauses)}\n')
            for cl in self.clauses:
                f.write(' '.join(str(x) for x in cl)+' 0\n')
