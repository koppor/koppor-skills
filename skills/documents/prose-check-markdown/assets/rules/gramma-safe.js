'use strict';
// LanguageTool bridge for textlint, a fixed copy of @textlint-rule/textlint-rule-gramma 1.0.2.
// The published rule reads `match.replacements[0].value` for every match. LanguageTool
// returns matches without replacements (e.g., style hints), the rule throws, and textlint
// drops all findings of the file. This copy reports such matches without a fix.
// check-md.mjs loads it in place of `@textlint-rule/gramma`, with the same options.
const { StringSource } = require('textlint-util-to-string');
const gramma = require('gramma');

const report = (context, options) => {
  const { Syntax, report, RuleError, fixer } = context;
  return {
    async [Syntax.Paragraph](node) {
      const source = new StringSource(node);
      const { matches } = await gramma.check(source.toString(), options);
      for (const match of matches) {
        const start = source.originalIndexFromIndex(match.offset);
        const end = source.originalIndexFromIndex(match.offset + match.length);
        const replacement = match.replacements && match.replacements[0] && match.replacements[0].value;
        const fix = start !== undefined && end !== undefined && typeof replacement === 'string'
          ? fixer.replaceTextRange([start, end], replacement)
          : undefined;
        report(node, new RuleError(match.message, { index: start, fix }));
      }
    },
  };
};

module.exports = { linter: report, fixer: report };
