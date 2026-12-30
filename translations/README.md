# Translations

English lives at the root of the site (`standard/`, `latin/`). Every other language has a folder
with the same file names, which is also its address: `it/standard/waltz.md` is `/it/standard/waltz.html`.
Pages not translated yet are linked in English.

Translated pages are generated, so that the same text is always translated the same way:

    python translations/build.py it standard/waltz standard/technique
    python translations/check.py it

To correct a translation, edit the files in `translations/it/` and build again. **Changes made directly
in `it/standard/` are lost at the next build.**

- `figures.tsv`: figure names, one per line. They stay in English, as in Italian, unless a translation
  follows after a tab: then the page shows it with the original in parentheses.
- `phrases.tsv`: all other texts. `@` stands for a link.
- `rules.py`: patterns, such as alignments, footwork and amounts of turn.

## Adding a language

1. Add it to `_data/languages.yml`, and its `lang` default to `_config.yml`.
2. Copy `_data/i18n/en.yml` to `_data/i18n/<code>.yml` and translate it. Add `dances` and `untranslated` as in `it.yml`.
3. Copy `it/index.html` to `<code>/index.html`.
4. Create `translations/<code>/` with the three files above and add its terms to `check.py`.
