export default function HomePage() {
  return (
    <div className="container py-8">
      <section className="mx-auto flex max-w-[980px] flex-col items-center gap-2 py-8 md:py-12 md:pb-8 lg:py-24 lg:pb-20">
        <h1 className="text-center text-3xl font-bold leading-tight tracking-tighter md:text-5xl lg:leading-[1.1]">
          政治家の発言の一貫性を
          <br className="hidden sm:inline" />
          透明化する
        </h1>
        <p className="max-w-[750px] text-center text-lg text-muted-foreground sm:text-xl">
          X（旧Twitter）と国会議事録から政治家の発言を収集・分析し、
          発言の一貫性を客観的に可視化します。
          誠実な政治家が報われる社会インフラの構築を目指して。
        </p>
        <div className="flex w-full items-center justify-center space-x-4 py-4 md:pb-10">
          <a
            className="inline-flex items-center justify-center rounded-md bg-primary px-8 py-2 text-sm font-medium text-primary-foreground shadow transition-colors hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50"
            href="/politicians"
          >
            政治家一覧を見る
          </a>
          <a
            className="inline-flex items-center justify-center rounded-md border border-input bg-background px-8 py-2 text-sm font-medium shadow-sm transition-colors hover:bg-accent hover:text-accent-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50"
            href="/about"
          >
            詳しく知る
          </a>
        </div>
      </section>

      <section className="mx-auto max-w-[980px] py-8">
        <h2 className="mb-8 text-2xl font-bold tracking-tight">主な機能</h2>
        <div className="grid gap-6 md:grid-cols-3">
          <div className="rounded-lg border bg-card p-6">
            <h3 className="mb-2 text-lg font-semibold">発言収集</h3>
            <p className="text-sm text-muted-foreground">
              X（旧Twitter）の投稿と国会議事録から政治家の発言を自動収集し、
              時系列で整理します。
            </p>
          </div>
          <div className="rounded-lg border bg-card p-6">
            <h3 className="mb-2 text-lg font-semibold">一貫性分析</h3>
            <p className="text-sm text-muted-foreground">
              AIを活用して同一トピックに関する発言の一貫性を分析し、
              客観的なスコアを算出します。
            </p>
          </div>
          <div className="rounded-lg border bg-card p-6">
            <h3 className="mb-2 text-lg font-semibold">透明な可視化</h3>
            <p className="text-sm text-muted-foreground">
              分析結果をわかりやすく可視化し、
              有権者が事実に基づいた判断ができるよう支援します。
            </p>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-[980px] py-8">
        <h2 className="mb-8 text-2xl font-bold tracking-tight">プロジェクトの意義</h2>
        <div className="space-y-4 text-muted-foreground">
          <p>
            現在の政治において、政治家の発言に対する責任が十分に機能していません。
            異なる聴衆に異なるメッセージを送ったり、過去の発言をなかったことにしたり、
            選挙前後で主張を変えてもペナルティがない状況が続いています。
          </p>
          <p>
            このプロジェクトは、単なる「監視ツール」ではありません。
            「誠実な政治家が報われる社会インフラ」を作ることが本質的な目的です。
            技術の力で情報の非対称性を解消し、民主主義の質を向上させることを目指しています。
          </p>
        </div>
      </section>
    </div>
  );
}
