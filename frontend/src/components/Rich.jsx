// Tiny formatter for chat replies: **bold**, "- " bullet lines, "1. " numbered lines, blank-line paragraphs. (No HTML injection.)
export default function Rich({ text }) {
  const inline = (s) => s.split(/(\*\*[^*]+\*\*)/g).map((p, i) => (p.startsWith('**') ? <strong key={i}>{p.slice(2, -2)}</strong> : p))
  const blocks = []
  let list = []
  const flush = () => { if (list.length) { blocks.push(<ul key={blocks.length}>{list.map((l, i) => <li key={i}>{inline(l)}</li>)}</ul>); list = [] } }
  text.split('\n').forEach((line) => {
    if (/^\s*(- |\d+\. )/.test(line)) list.push(line.replace(/^\s*(- |\d+\. )/, ''))
    else { flush(); if (line.trim()) blocks.push(<p key={blocks.length}>{inline(line)}</p>) }
  })
  flush()
  return <>{blocks}</>
}
