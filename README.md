# ARB Check 0.4.1

Offline Flutter translation checks · Проверка переводов Flutter без сети

Распакуйте архив, откройте папку arb-check в терминале. Нужен Python 3.10+ без дополнительных пакетов. Примеры вымышлены. Утилита только читает файлы и выводит отчёт. Первым укажите эталон, затем один или несколько переводов.

Extract the archive and open arb-check in a terminal. Run with Python 3.10+ and the standard library. Supply the reference file first, then one or more translations. All examples are synthetic.

```sh
python3 -B arbcheck.py examples/en.arb examples/ru.arb examples/ko.arb
python3 -B arbcheck.py --json examples/en.arb examples/broken.arb
python3 -B -m unittest -v
```

| Code | English | Русский |
|---|---|---|
| 0 | No findings within scope | Проверки пройдены в пределах описанных правил |
| 1 | Findings or manual review | Есть замечания или требуется ручная проверка |
| 2 | Input error | Ошибка чтения, JSON, дубликат ключа или неверные аргументы |

The second example intentionally returns 1. Во втором примере ожидаются три замечания и код 1.

- missing / extra — missing or additional key / отсутствующий или лишний ключ
- blank / not-string — blank or invalid value / пустая строка или неверный тип
- placeholders — different sets of simple named arguments such as `{name}` / различаются наборы имён подстановок
- manual-review — complex or unmatched braces / сложные конструкции или непарные скобки

## Limits / Ограничения

Checks shared values and key coverage. Ignores metadata keys starting with @. Does not validate translation meaning, full ICU syntax, argument types, repetition or language. Review language-specific categories and quoting manually. Reports contain filenames and key names, so review before sharing.

Значения сверяются для общих ключей. Метаданные с @ пропускаются. Смысл перевода, язык, типы и число повторов аргументов не проверяются. Проверяйте языковые правила и экранирование вручную. Отчёт содержит имена файлов и ключи. Перед передачей проверьте их.

## License / Лицензия

MIT applies to the original ARB Check code, tests, examples and documentation only (LICENSE). Unicode-derived data in categories.json carries the separate Unicode License v3 (NOTICE). Keep both notices when redistributing. No rights to any external project or trademark are granted.

MIT распространяется только на собственный код, тесты, примеры и документацию ARB Check. Для данных Unicode в categories.json действует отдельная лицензия Unicode v3. Сохраняйте LICENSE и NOTICE при распространении. Права на другие проекты и товарные знаки не предоставляются.

## ICU and GitHub Actions / Сложные формы и автоматическая проверка

0.4.1 checks nested plural, selectordinal and select. Each requires other and unique labels. A branches finding signals changed control variables, selector kinds, exact numeric cases or select labels. Plural categories can vary by language. Arguments are compared across a message, not per branch. Offsets and quoted syntax require manual review.

Проверяются вложенные plural, selectordinal и select. Обязательна ветка other, дубли вариантов запрещены. Код branches означает различие переменных выбора, типов, точных числовых вариантов или меток select. Категории множественного числа могут различаться. Аргументы сравниваются для сообщения целиком. Перенос подстановки между ветками может остаться незамеченным. Смещения и кавычки ICU требуют ручной проверки.

The workflow runs tests and synthetic examples only. To enable it later, put the package contents including .github at repository root. Review usage limits first. Never commit private translations to a public repository.

Шаблон .github/workflows/check.yml запускает тесты и вымышленные примеры. Для будущего подключения содержимое архива внутри arb-check, включая .github, должно находиться в корне отдельного репозитория. До включения проверьте лимиты. Закрытые переводы не публикуйте.

## 0.4.1 · Language checks / Языковые проверки

```sh
python3 -B arbcheck.py --languages examples/en.arb examples/ru.arb examples/ko.arb
```

Проверяются категории количественных и порядковых числительных в переводах по @@locale. Эталон задаёт структуру. Для языковой проверки самого эталона передайте его ещё раз как перевод. Проверка включается флагом --languages. Текст и грамматика предложений не оцениваются. Все замечания дают код 1, включая рекомендации.

- unexpected-category — категория не используется в профиле языка. Проверьте намеренные исключения Flutter.
- review-fallback — часть форм попадёт в other. Это может быть намеренно, особенно с точными числами =0, =1.
- locale-review — нет базового профиля или указан регион/письменность. Нужна ручная проверка.

72 locale profiles use Node 24.24.0 Intl.PluralRules (CLDR 48). For ba, tt and tg, ICU 76 returns only other for both kinds, matching root. We check against that runtime fallback and flag plural messages for human review. This does not establish native grammar. Run verify_icu.py only on Linux with libicui18n.so.76 for the optional check.

72 профиля используют категории CLDR 48 через Node. Для ba, tt и tg проверяется резервная форма other из ICU 76. В этих трёх профилях сообщения с множественным числом требуют ручной проверки. Это не проверка качества перевода или распознавания речи.

Counting convention / Метод подсчёта
The 81 rows in the TinyASR benchmark are grouped into 75 profiles by combining writing variants of Chinese, Japanese, Serbian and Uzbek. Norwegian Bokmål and Nynorsk are separate, as are Kurmanji and Sorani. We map no to nb. These are project conventions, not an official mapping from audio packs. Three extra profiles (ga, cy, mt) remain available outside this count. See categories.json for all codes.

81 строка таблицы TinyASR сведена к 75 профилям. Объединены варианты китайской, японской, сербской и узбекской письменности. Норвежские букмол и нюнорск, курманджи и сорани учитываются раздельно. Дополнительно сохранены ga, cy, mt вне основного списка. Соответствие профилей аудиопакетам условное.

https://huggingface.co/TelegramMessenger/TinyASR
https://www.unicode.org/cldr/charts/48/supplemental/language_plural_rules.html
