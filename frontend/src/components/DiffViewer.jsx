import React from 'react';

export default function DiffViewer({ originalText = '', suggestedText = '' }) {
  // Simple word-by-word diff algorithm
  const computeWordDiff = (orig, sug) => {
    const origWords = orig.split(/\s+/).filter(Boolean);
    const sugWords = sug.split(/\s+/).filter(Boolean);

    // LCS (Longest Common Subsequence) based diffing for accuracy
    const dp = Array(origWords.length + 1)
      .fill(null)
      .map(() => Array(sugWords.length + 1).fill(0));

    for (let i = 1; i <= origWords.length; i++) {
      for (let j = 1; j <= sugWords.length; j++) {
        if (origWords[i - 1].toLowerCase() === sugWords[j - 1].toLowerCase()) {
          dp[i][j] = dp[i - 1][j - 1] + 1;
        } else {
          dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
        }
      }
    }

    let i = origWords.length;
    let j = sugWords.length;
    const diff = [];

    while (i > 0 || j > 0) {
      if (
        i > 0 &&
        j > 0 &&
        origWords[i - 1].toLowerCase() === sugWords[j - 1].toLowerCase()
      ) {
        diff.unshift({ type: 'unchanged', word: sugWords[j - 1] });
        i--;
        j--;
      } else if (j > 0 && (i === 0 || dp[i][j - 1] >= dp[i - 1][j])) {
        diff.unshift({ type: 'added', word: sugWords[j - 1] });
        j--;
      } else if (i > 0 && (j === 0 || dp[i][j - 1] < dp[i - 1][j])) {
        diff.unshift({ type: 'removed', word: origWords[i - 1] });
        i--;
      }
    }

    return diff;
  };

  const wordDiff = computeWordDiff(originalText, suggestedText);

  return (
    <div className="p-3 bg-slate-900 text-slate-100 rounded-lg font-sans text-xs leading-relaxed overflow-x-auto select-text">
      <div className="flex flex-wrap gap-1">
        {wordDiff.map((item, idx) => {
          if (item.type === 'added') {
            return (
              <span
                key={idx}
                className="bg-emerald-500/30 text-emerald-200 font-medium px-1 rounded border border-emerald-500/40"
              >
                +{item.word}
              </span>
            );
          }
          if (item.type === 'removed') {
            return (
              <span
                key={idx}
                className="bg-rose-500/30 text-rose-300 line-through px-1 rounded border border-rose-500/40 opacity-80"
              >
                -{item.word}
              </span>
            );
          }
          return (
            <span key={idx} className="text-slate-200">
              {item.word}
            </span>
          );
        })}
      </div>
    </div>
  );
}
