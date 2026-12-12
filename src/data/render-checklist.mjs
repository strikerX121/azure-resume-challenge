// Narrow renderer for the approved static checklist, not user-supplied Markdown.
export function renderChecklist(source) {
  const escape = text => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
  const inline = text => escape(text).replace(/https:\/\/[^\s<]+/g, url => `<a href="${url}">${url}</a>`);
  return source.trim().split(/\r?\n\s*\r?\n/).map(block => {
    const heading = block.match(/^(#{1,3}) (.+)$/);
    if (heading) return `<h${heading[1].length}>${inline(heading[2])}</h${heading[1].length}>`;
    const lines = block.split(/\r?\n/);
    if (lines.every(line => line.startsWith('- '))) return '<ul>' + lines.map(line => `<li>${inline(line.slice(2))}</li>`).join('') + '</ul>';
    if (/^\d+\. [^_]/.test(lines[0]) && !lines[0].startsWith('1. Gap:')) {
      const title = lines.shift();
      return `<section class="readiness-check"><h3>${inline(title)}</h3><p>${lines.map(inline).join('<br>')}</p></section>`;
    }
    return `<p>${lines.map(inline).join('<br>')}</p>`;
  }).join('\n');
}
