export function WorkbenchLayout({ left, main, right }: { left: React.ReactNode; main: React.ReactNode; right: React.ReactNode }) {
  return (
    <section className="workbenchGrid">
      <aside className="panel stack">{left}</aside>
      <section className="panel">{main}</section>
      <aside className="panel">{right}</aside>
    </section>
  );
}
