export function CandidateTags({ tags = [] }: { tags?: string[] }) {
  if (!tags.length) return <span className="muted">暂无标签</span>;
  return (
    <div className="tagList">
      {tags.map((tag) => <span className="candidateTag" key={tag}>{tag}</span>)}
    </div>
  );
}
