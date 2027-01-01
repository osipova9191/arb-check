import unittest, tempfile, io, contextlib, json
from pathlib import Path
from arbcheck import compare, main

class Tests(unittest.TestCase):
    def test_cases(self):
        cases = [
            ({"a":"x"}, {}, "missing"), ({},{"a":"x"},"extra"),
            ({"a":"x"},{"a":"  "},"blank"), ({"a":"x"},{"a":1},"not-string"),
            ({"a":"{x}"},{"a":"{z}"},"placeholders"),
            ({"a":"hi"},{"a":"{z}"},"placeholders"),
            ({"a":"{x}{y}"},{"a":"{y}{x}"},None),
            ({"a":"{n, plural, offset:1 other{items}}"},{"a":"x"},"manual-review"),
            ({"a":"x"},{"a":"{x"},"manual-review")]
        for a,b,code in cases:
            with self.subTest(code=code):
                self.assertEqual([i["code"] for i in compare(a,b)], [code] if code else [])

    def run_cli(self, files, expected):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["--json"]+files),expected)
        return json.loads(output.getvalue())

    def test_locales(self):
        results=self.run_cli(["examples/en.arb","examples/ru.arb","examples/ko.arb"],0)
        self.assertEqual([r["keys"] for r in results],[2,2])

    def test_broken(self):
        r=self.run_cli(["examples/en.arb","examples/broken.arb"],1)
        self.assertEqual(len(r[0]["issues"]),3)

    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.arb"
            for val in ['{"k":"secret","k":1}', '{', '[]', '{"x":NaN}']:
                with self.subTest(val=val):
                    p.write_text(val, encoding='utf8')
                    r=self.run_cli([str(p),"examples/en.arb"],2)
                    self.assertNotIn("secret",str(r))

    def test_io_error(self):
        self.run_cli(["examples/en.arb","examples/no-such-file.arb","examples/broken.arb"],2)

class Complex(unittest.TestCase):
    def test_branches(self):
        original="{n, plural, =0{None} one{One} other{{name}: #}}"
        for target, expected in [
            ("{n, plural, =0{Нет} few{Мало} other{{name}: #}}",[]),
            ("{n, plural, =0{없음} other{{name}: #}}",[]),
            (original.replace("=0{None}",""),["branches"]),
            (original.replace("name","user"),["placeholders"]),
            (original.replace("other","few"),["manual-review"]),
            (original.replace("one","other"),["manual-review"]),
            (original.replace("plural","selectordinal"),["branches"])]:
            with self.subTest(target=target):
                self.assertEqual([v["code"] for v in compare({"k":original},{"k":target})],expected)

    def test_select(self):
        base="{role, select, admin{{n, plural, other{#}}} other{Guest}}"
        self.assertEqual(compare({"a":base},{"a":base}),[])
        self.assertEqual(compare({"a":base},{"a":base.replace("admin","owner")})[0]["code"],"branches")

    def test_quoted(self):
        self.assertEqual(compare({"a":"'{x}'"},{"a":"x"})[0]["code"],"manual-review")

    def test_lost_plural(self):
        self.assertEqual([r['code'] for r in compare({'a':'{n, plural, other{items}}'},{'a':'x'})],['placeholders','branches'])
