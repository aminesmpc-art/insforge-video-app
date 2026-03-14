import { Check, Info } from 'lucide-react';

const tiers = [
  {
    name: 'Starter',
    id: 'starter',
    price: '$9',
    description: 'Perfect for individual creators testing the waters.',
    features: [
      '10 Video Analyses',
      'Image & Motion Prompts',
      'Standard Processing Speed',
      'JSON Exports',
    ],
  },
  {
    name: 'Pro Creator',
    id: 'pro',
    price: '$29',
    description: 'The ultimate toolkit for agencies and heavy users.',
    features: [
      '50 Video Analyses',
      'Priority Vision Processing (2x Speed)',
      'Image & Motion Prompts',
      'JSON & CSV Exports',
      'API Access (Coming Soon)',
    ],
    mostPopular: true,
  },
];

export default function PricingPage() {
  return (
    <div className="bg-white py-24 sm:py-32 min-h-screen">
      <div className="mx-auto max-w-7xl px-6 lg:px-8">
        <div className="mx-auto max-w-4xl text-center">
          <h2 className="text-base font-semibold leading-7 text-primary-600">Pricing</h2>
          <p className="mt-2 text-4xl font-bold tracking-tight text-gray-900 sm:text-5xl">
            Scale your prompting workflow
          </p>
        </div>
        <p className="mx-auto mt-6 max-w-2xl text-center text-lg leading-8 text-gray-600">
          No subscriptions, no hidden fees. Just grab the credits you need and start extracting cinematic details from your references immediately. 1 Analysis = 1 Credit.
        </p>
        
        <div className="mt-8 flex justify-center">
            <div className="bg-primary-50 text-primary-700 px-6 py-3 rounded-full flex gap-3 items-center font-medium shadow-sm border border-primary-100">
               <Info className="w-5 h-5 text-primary-500" />
               New accounts automatically start with 3 free credits. No credit card required.
            </div>
        </div>

        <div className="mx-auto mt-16 grid max-w-lg grid-cols-1 gap-y-6 sm:mt-20 lg:max-w-4xl lg:grid-cols-2 lg:gap-x-8">
          {tiers.map((tier) => (
            <div
              key={tier.id}
              className={`rounded-3xl p-8 xl:p-10 transition-all ${
                tier.mostPopular
                  ? 'bg-gray-900 border border-gray-900 shadow-2xl relative scale-105'
                  : 'bg-white border border-gray-200 shadow-sm hover:shadow-md'
              }`}
            >
              {tier.mostPopular && (
                <p className="absolute top-0 -translate-y-1/2 bg-primary-600 px-4 py-1.5 text-xs font-semibold leading-5 text-white shadow-sm rounded-full right-8 uppercase tracking-wide">
                  Most Popular
                </p>
              )}
              <div className="flex items-center justify-between gap-x-4">
                <h3
                  className={`text-2xl font-bold leading-8 ${
                    tier.mostPopular ? 'text-white' : 'text-gray-900'
                  }`}
                >
                  {tier.name}
                </h3>
              </div>
              <p
                className={`mt-4 text-sm leading-6 ${
                  tier.mostPopular ? 'text-gray-300' : 'text-gray-600'
                }`}
              >
                {tier.description}
              </p>
              <p className="mt-6 flex items-baseline gap-x-1">
                <span
                  className={`text-5xl font-bold tracking-tight ${
                    tier.mostPopular ? 'text-white' : 'text-gray-900'
                  }`}
                >
                  {tier.price}
                </span>
                <span
                  className={`text-sm font-semibold leading-6 ${
                    tier.mostPopular ? 'text-gray-400' : 'text-gray-500'
                  }`}
                >
                  /one-time
                </span>
              </p>
              <button
                className={`mt-8 block w-full rounded-xl px-4 py-3.5 text-center text-sm font-semibold leading-6 transition-all ${
                  tier.mostPopular
                    ? 'bg-primary-600 text-white shadow-sm hover:bg-primary-500 focus-visible:outline-primary-600 hover:-translate-y-0.5 shadow-primary-500/30'
                    : 'text-primary-600 ring-1 ring-inset ring-primary-200 hover:ring-primary-300 bg-primary-50/50 hover:bg-primary-50'
                }`}
              >
                Buy {tier.name} Credits
              </button>
              <ul
                role="list"
                className={`mt-10 space-y-4 text-sm leading-6 ${
                  tier.mostPopular ? 'text-gray-300' : 'text-gray-600'
                }`}
              >
                {tier.features.map((feature) => (
                  <li key={feature} className="flex gap-x-3">
                    <Check
                      className={`h-5 w-5 flex-none ${
                        tier.mostPopular ? 'text-primary-400' : 'text-primary-600'
                      }`}
                      aria-hidden="true"
                    />
                    {feature}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}