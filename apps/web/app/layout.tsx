import "./style.css";

export const metadata = { title: "Hypothiq · Experiment workbench" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
