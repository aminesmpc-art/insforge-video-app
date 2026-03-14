import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  metadataBase: new URL('https://promptextractor.com'),
  title: {
    default: 'PromptExtractor - Extract AI Prompts from Any Video',
    template: '%s | PromptExtractor',
  },
  description:
    'Reverse-engineer any video into AI prompts. Get cinematic image and motion prompts for Midjourney, DALL-E, Veo, and more. Free trial available.',
  keywords: [
    'AI video analysis',
    'prompt extraction',
    'video to prompt',
    'Midjourney prompts',
    'Veo prompts',
    'AI filmmaking',
    'video reverse engineering',
    'cinematic prompts',
  ],
  authors: [{ name: 'PromptExtractor' }],
  creator: 'PromptExtractor',
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://promptextractor.com',
    siteName: 'PromptExtractor',
    title: 'PromptExtractor - Extract AI Prompts from Any Video',
    description:
      'Reverse-engineer any video into AI prompts. Get cinematic image and motion prompts instantly.',
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: 'PromptExtractor - AI Video Analysis',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'PromptExtractor - Extract AI Prompts from Any Video',
    description:
      'Reverse-engineer any video into AI prompts. Get cinematic image and motion prompts instantly.',
    images: ['/og-image.png'],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const jsonLd = {
    '@context': 'https://schema.org',
    '@type': 'SoftwareApplication',
    name: 'PromptExtractor',
    applicationCategory: 'MultimediaApplication',
    operatingSystem: 'Web',
    description: 'AI-powered video prompt extraction for image and video generation tools.',
    offers: {
      '@type': 'Offer',
      price: '0',
      priceCurrency: 'USD',
    },
  };

  return (
    <html lang="en">
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </head>
      <body className={inter.className}>
        <nav className="border-b border-gray-200 bg-white">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="flex h-16 items-center justify-between">
              <a href="/" className="flex items-center gap-2">
                <span className="text-2xl font-bold text-primary-600">
                  PromptExtractor
                </span>
              </a>
              <div className="flex items-center gap-6">
                <a
                  href="/pricing"
                  className="text-gray-600 hover:text-gray-900"
                >
                  Pricing
                </a>
                <a
                  href="/dashboard"
                  className="text-gray-600 hover:text-gray-900"
                >
                  Dashboard
                </a>
                <a
                  href="/login"
                  className="rounded-lg bg-primary-600 px-4 py-2 text-white hover:bg-primary-700"
                >
                  Sign In
                </a>
              </div>
            </div>
          </div>
        </nav>
        <main>{children}</main>
        <footer className="border-t border-gray-200 bg-gray-50 py-12">
          <div className="mx-auto max-w-7xl px-4 text-center text-gray-600">
            <p>&copy; 2026 PromptExtractor. All rights reserved.</p>
          </div>
        </footer>
      </body>
    </html>
  );
}
