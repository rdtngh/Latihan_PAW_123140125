import "./globals.css";

export const metadata = { title: "Ringkas Pengumuman" };

export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  );
}
