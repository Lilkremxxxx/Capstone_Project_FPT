type Props = { eyebrow: string; title: string; description?: string };

export function PageHeader({ eyebrow, title, description }: Props) {
  return (
    <header className="space-y-1">
      <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">{eyebrow}</p>
      <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">{title}</h1>
      {description ? <p className="text-muted-foreground">{description}</p> : null}
    </header>
  );
}
