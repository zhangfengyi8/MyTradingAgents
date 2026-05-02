import './globals.css';
import type { Metadata } from 'next';
import type { ReactNode } from 'react';


export const metadata: Metadata = {
  title: 'MyTradingAgents',
  description: 'AI 投研与资产配置 MVP',
};


type RootLayoutProps = {
  children: ReactNode;
};


const RootLayout = ({ children }: RootLayoutProps) => {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
};


export default RootLayout;
