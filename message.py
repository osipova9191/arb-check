"""Conservative subset of ICU message syntax."""
import re

class Parser:
    def __init__(self,text):
        self.s=text.replace("''","")
        self.i=0
        self.args=set()
        self.forms=set()
        self.labels=[]

    def token(self,pat):
        m=re.compile(r'\s*('+pat+r')\s*').match(self.s,self.i)
        if not m:
            raise ValueError
        self.i=m.end()
        return m[1]

    def scan(self,depth=0):
        if depth>32:
            raise ValueError
        while self.i<len(self.s):
            c=self.s[self.i]
            self.i+=1
            if c=="'" and self.s[self.i:self.i+1] in ("{","}","#"):
                raise ValueError
            if c=='}':
                if not depth:
                    raise ValueError
                return
            if c!='{':
                continue
            key=self.token(r'[A-Za-z_]\w*')
            self.args.add(key)
            if self.token('[},]')=='}':
                continue
            kind=self.token('plural|selectordinal|select')
            self.token(',')
            seen=set()
            while True:
                label=self.token(r'[\w-]+|=\d+|}')
                if label=='}':
                    break
                if label in seen or (kind=='select' and label.startswith('=')):
                    raise ValueError
                if kind!='select' and not label.startswith('=') and label not in ('one','two','zero','few','many','other'):
                    raise ValueError
                seen.add(label)
                self.token('{')
                self.scan(depth+1)
            if 'other' not in seen:
                raise ValueError
            if kind!="select": self.labels.append((kind,{v for v in seen if not v.startswith("=")}))
            fixed=tuple(sorted(x for x in seen if kind=='select' or x.startswith('=')))
            self.forms.add((key,kind,fixed))
        if depth:
            raise ValueError

def signature(text):
    p=Parser(text)
    p.scan()
    return p.args,p.forms

def check_language(text, rules):
    p=Parser(text)
    try:
        p.scan()
    except ValueError:
        return []
    if not p.labels:
        return []
    if not rules:
        return ["locale-review"]
    issues=set()
    for kind,labels in p.labels:
        valid=set(rules[kind])
        if labels-valid:
            issues.add("unexpected-category")
        if valid-labels:
            issues.add("review-fallback")
    return sorted(issues)
