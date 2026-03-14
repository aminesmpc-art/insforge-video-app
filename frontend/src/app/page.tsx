import { Upload, Sparkles, Download, Zap, MoveRight, Video, Image as ImageIcon, Stars } from 'lucide-react';
import Link from 'next/link';

export default function Home() {
  return (
    <div className="min-h-screen bg-white selection:bg-primary-200 selection:text-primary-900">
      {/* Decorative Blob */}
      <div className="pointer-events-none absolute inset-x-0 -top-40 -z-10 transform-gpu overflow-hidden blur-3xl sm:-top-80" aria-hidden="true">
        <div className="relative left-[calc(50%-11rem)] aspect-[1155/678] w-[36.125rem] -translate-x-1/2 rotate-[30deg] bg-gradient-to-tr from-[#ff80b5] to-[#9089fc] opacity-20 sm:left-[calc(50%-30rem)] sm:w-[72.1875rem]" style={{ clipPath: 'polygon(74.1% 44.1%, 100% 61.6%, 97.5% 26.9%, 85.5% 0.1%, 80.7% 2%, 72.5% 32.5%, 60.2% 62.4%, 52.4% 68.1%, 47.5% 58.3%, 45.2% 34.5%, 27.5% 76.7%, 0.1% 64.9%, 17.9% 100%, 27.6% 76.8%, 76.1% 97.7%, 74.1% 44.1%)' }}></div>
      </div>

      {/* Hero Section */}
      <section className="relative px-6 pt-24 lg:px-8 pb-32">
        <div className="mx-auto max-w-4xl text-center">
          <div className="mb-8 flex justify-center sm:flex">
            <span className="relative rounded-full px-3 py-1 text-sm leading-6 text-gray-600 ring-1 ring-gray-900/10 hover:ring-gray-900/20">
              Powered by advanced Vision AI Models.{' '}
              <Link href="/signup" className="font-semibold text-primary-600">
                <span className="absolute inset-0" aria-hidden="true" />
                Start analyzing <span aria-hidden="true">&rarr;</span>
              </Link>
            </span>
          </div>
          <h1 className="text-5xl font-extrabold tracking-tight text-gray-900 sm:text-7xl drop-shadow-sm">
            Extract Cinematic Prompts <br className="hidden md:block"/>
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-purple-600 block mt-2">from Any Video</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg md:text-xl leading-8 text-gray-600">
            Reverse-engineer videos into hyper-detailed prompts for leading image and video AI models. Uncover the secrets of cinematic lighting, physics, and camera motion in seconds.
          </p>
          <div className="mt-10 flex items-center justify-center gap-x-6">
            <Link
              href="/dashboard"
              className="group flex items-center gap-2 rounded-full bg-primary-600 px-8 py-4 text-sm md:text-base font-semibold text-white shadow-lg transition-all hover:bg-primary-500 hover:shadow-primary-500/30 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-600"
            >
              Start Extracting For Free
              <MoveRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </Link>
            <Link href="#how-it-works" className="text-sm md:text-base font-semibold leading-6 text-gray-900 hover:text-gray-600 transition-colors">
              See how it works <span aria-hidden="true">↓</span>
            </Link>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-24 sm:py-32 bg-gray-50 rounded-b-[3rem]">
        <div className="mx-auto max-w-7xl px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="text-base font-semibold leading-7 text-primary-600">Workflow</h2>
            <p className="mt-2 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl">
              Turn Inspiration into Implementation
            </p>
            <p className="mt-6 text-lg leading-8 text-gray-600">
              Stop guessing prompt structures. Upload any reference video and let our AI models dissect the exact composition, lighting, and movement for you.
            </p>
          </div>

          <div className="mx-auto mt-16 max-w-2xl sm:mt-20 lg:mt-24 lg:max-w-none">
            <dl className="grid max-w-xl grid-cols-1 gap-x-8 gap-y-16 lg:max-w-none lg:grid-cols-3">
              <div className="flex flex-col bg-white rounded-3xl p-8 shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
                <dt className="flex items-center gap-x-3 text-xl font-semibold leading-7 text-gray-900">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100 mb-4">
                    <Upload className="h-6 w-6 text-primary-600" aria-hidden="true" />
                  </div>
                </dt>
                <dd className="mt-1 flex flex-auto flex-col text-base leading-7 text-gray-600">
                  <h3 className="text-lg font-bold text-gray-900 mb-2">1. Upload Video</h3>
                  <p className="flex-auto">Drop any video file up to 500MB. Whether it&apos;s a mood board clip, TikTok trend, or a Hollywood movie snippet.</p>
                </dd>
              </div>
              <div className="flex flex-col bg-white rounded-3xl p-8 shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
                <dt className="flex items-center gap-x-3 text-xl font-semibold leading-7 text-gray-900">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-purple-100 mb-4">
                    <Sparkles className="h-6 w-6 text-purple-600" aria-hidden="true" />
                  </div>
                </dt>
                <dd className="mt-1 flex flex-auto flex-col text-base leading-7 text-gray-600">
                  <h3 className="text-lg font-bold text-gray-900 mb-2">2. Intelligent Analysis</h3>
                  <p className="flex-auto">Our specialized AI vision models slice the video into key frames, extracting environment, lighting, and motion physics.</p>
                </dd>
              </div>
              <div className="flex flex-col bg-white rounded-3xl p-8 shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
                <dt className="flex items-center gap-x-3 text-xl font-semibold leading-7 text-gray-900">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-green-100 mb-4">
                    <Download className="h-6 w-6 text-green-600" aria-hidden="true" />
                  </div>
                </dt>
                <dd className="mt-1 flex flex-auto flex-col text-base leading-7 text-gray-600">
                  <h3 className="text-lg font-bold text-gray-900 mb-2">3. Extract Prompts</h3>
                  <p className="flex-auto">Instantly retrieve perfectly structured prompts for Midjourney, DALL-E, Sora, Veo, and more. Copy-paste ready.</p>
                </dd>
              </div>
            </dl>
          </div>
        </div>
      </section>

      {/* Capabilities Overview */}
      <section className="py-24 sm:py-32 relative overflow-hidden">
        <div className="mx-auto max-w-7xl px-6 lg:px-8">
          <div className="mx-auto max-w-2xl lg:mx-0 lg:max-w-none">
            <h2 className="text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl text-center mb-16">
              Tailored For Leading GenAI Tools
            </h2>
            <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
              <div className="relative overflow-hidden rounded-3xl bg-gray-900 px-8 py-12 shadow-2xl sm:px-12 lg:px-16 flex flex-col justify-between">
                <div>
                  <ImageIcon className="h-10 w-10 text-primary-400 mb-6" />
                  <h3 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">Static Image Generation</h3>
                  <p className="mt-4 text-base text-gray-300 leading-relaxed">
                    Designed for Midjourney, DALL-E 3, and Stable Diffusion. We parse hyper-detailed variables from the first frame.
                  </p>
                  <ul className="mt-6 space-y-3 text-sm text-gray-400">
                    <li className="flex gap-2"><Stars className="w-5 h-5 text-primary-500"/> Subject & Environment Details</li>
                    <li className="flex gap-2"><Stars className="w-5 h-5 text-primary-500"/> Volumetric and Directional Lighting</li>
                    <li className="flex gap-2"><Stars className="w-5 h-5 text-primary-500"/> Camera Lens, Aperture, & Film Stock</li>
                  </ul>
                </div>
              </div>

              <div className="relative overflow-hidden rounded-3xl bg-primary-900 px-8 py-12 shadow-2xl sm:px-12 lg:px-16 flex flex-col justify-between">
                <div>
                  <Video className="h-10 w-10 text-white mb-6" />
                  <h3 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">Dynamic Motion Prompts</h3>
                  <p className="mt-4 text-base text-primary-200 leading-relaxed">
                    Optimized for Sora, Veo, Runway Gen-3, and Pika. Master the art of complex camera movements and fluid physics.
                  </p>
                  <ul className="mt-6 space-y-3 text-sm text-primary-200">
                    <li className="flex gap-2"><Stars className="w-5 h-5 text-white"/> Camera Pan, Tilt, Tracking, and Dolly</li>
                    <li className="flex gap-2"><Stars className="w-5 h-5 text-white"/> Subject Actions and Fluid Motion</li>
                    <li className="flex gap-2"><Stars className="w-5 h-5 text-white"/> Real-World Physics and Pacing Settings</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative isolate px-6 py-24 sm:py-32 lg:px-8 border-t border-gray-100 bg-gradient-to-b from-white to-gray-50">
        <div className="mx-auto max-w-2xl text-center">
          <div className="flex justify-center mb-6">
            <div className="rounded-full bg-primary-100 p-4 shadow-inner">
              <Zap className="h-10 w-10 text-primary-600" />
            </div>
          </div>
          <h2 className="text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl">
            Ready to upgrade your prompting?
          </h2>
          <p className="mx-auto mt-6 max-w-xl text-lg leading-8 text-gray-600">
            Sign up today and get 3 free high-fidelity video analyses. No credit card required. Experience the power of reverse-engineering.
          </p>
          <div className="mt-10 flex items-center justify-center gap-x-6">
            <Link
              href="/signup"
              className="rounded-full bg-primary-600 px-8 py-4 text-base font-semibold text-white shadow-sm hover:bg-primary-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-600 transition-all hover:scale-105"
            >
              Get Started Free
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}