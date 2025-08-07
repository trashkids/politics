import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "政治家発言追跡システム",
  description: "政治家の発言の一貫性を追跡・可視化するWebアプリケーション",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ja">
      <body className="min-h-screen bg-background font-sans antialiased">
        <div className="relative flex min-h-screen flex-col">
          <header className="sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
            <div className="container flex h-14 max-w-screen-2xl items-center">
              <div className="mr-4 flex">
                <a className="mr-4 flex items-center space-x-2" href="/">
                  <span className="font-bold">政治家発言追跡システム</span>
                </a>
              </div>
              <nav className="flex flex-1 items-center space-x-4 lg:space-x-6">
                <a
                  className="text-sm font-medium transition-colors hover:text-primary"
                  href="/politicians"
                >
                  政治家一覧
                </a>
                <a
                  className="text-sm font-medium transition-colors hover:text-primary"
                  href="/search"
                >
                  発言検索
                </a>
                <a
                  className="text-sm font-medium transition-colors hover:text-primary"
                  href="/about"
                >
                  このサイトについて
                </a>
              </nav>
            </div>
          </header>
          <main className="flex-1">{children}</main>
          <footer className="border-t py-6 md:px-8 md:py-0">
            <div className="container flex flex-col items-center justify-between gap-4 md:h-24 md:flex-row">
              <p className="text-balance text-center text-sm leading-loose text-muted-foreground md:text-left">
                © 2025 政治家発言追跡システム. 誠実な政治家が報われる社会インフラを目指して
              </p>
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}
