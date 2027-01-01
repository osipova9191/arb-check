import json, unittest, tempfile,io,contextlib
from pathlib import Path
from arbcheck import main
from message import check_language
table=json.loads(Path('categories.json').read_text())
class Languages(unittest.TestCase):
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'sample.arb'
            for lang,rules in table.items():
                target.write_text(json.dumps({'@@locale':lang,'a':'{n, plural, other{#}}'}))
                with contextlib.redirect_stdout(io.StringIO()) as capture:
                    main([str(target),str(target),'--languages','--json'])
                expected=['locale-review'] if lang in ('ba','tt','tg') else ['review-fallback'] if len(rules['plural'])>1 else []
                self.assertEqual([i['code'] for i in json.loads(capture.getvalue())[0]['issues']],expected,lang)
    def test_matrix(self):
        self.assertEqual(sum(bool(x) for x in table.values()),78)
        for lang,r in table.items():
            if not r: continue
            for kind,cats in r.items():
                def fmt(cs):
                    return '{n, '+kind+', '+ ' '.join(k+'{#}' for k in cs)+'}'
                self.assertEqual(check_language(fmt(cats),r),[],lang)
                self.assertIn('review-fallback' if len(cats)>1 else 'unexpected-category',
                              check_language(fmt(['other'] if len(cats)>1 else ['one','other']),r),lang)
    def test_reference(self):
        for lang,cats in [('ru','few many one other'),('ko','other'),('en','one other'),('ar','few many one other two zero')]:
            self.assertEqual(table[lang]['plural'],cats.split())

    def test_malformed_for_every_language(self):
        for tag in table:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'case.arb'
                p.write_text(json.dumps({'@@locale':tag,'k':'{count, plural, one{A}}'}))
                with contextlib.redirect_stdout(io.StringIO()) as buf:
                    self.assertEqual(main([str(p),str(p),'--languages','--json']),1)
                self.assertIn('manual-review',buf.getvalue(),tag)
