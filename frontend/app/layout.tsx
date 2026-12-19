import type { ReactNode } from "react";

export const metadata = {
  title: "FaceSwap AI Studio",
  description: "Private, consent-based photo editing studio"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="fa" dir="rtl"><body style={{margin:0}}>{children}</body></html>;
}
