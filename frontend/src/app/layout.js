import './globals.css';
import AppWrapper from '@/components/AppWrapper';

export const metadata = {
  title: 'Research Paper Study Helper — AI-Powered Three-Pass Reading',
  description: 'Upload research papers and get AI-powered analysis using the Three-Pass Reading Method. Includes critique, multi-level explanations, citation networks, and conversational chat.',
  keywords: 'research papers, AI analysis, three-pass reading, academic papers, paper critique, citation network',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <AppWrapper>
          {children}
        </AppWrapper>
      </body>
    </html>
  );
}
