import { Link } from 'react-router-dom';

export default function HowItWorks() {
  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-4xl mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold text-gray-900 mb-8">How NeedX Works</h1>
        
        <div className="space-y-12">
          <div className="flex gap-6">
            <div className="flex-shrink-0 w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
              1
            </div>
            <div>
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                Tell Us What You Need
              </h2>
              <p className="text-gray-600">
                Simply describe what you're looking for in natural language. For example: 
                "I need a projector for a presentation tomorrow evening in Mumbai, budget under ₹2000."
              </p>
            </div>
          </div>

          <div className="flex gap-6">
            <div className="flex-shrink-0 w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
              2
            </div>
            <div>
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                AI Extracts Requirements
              </h2>
              <p className="text-gray-600">
                Our AI analyzes your description and extracts key information: item type, location, budget, timing, and purpose.
              </p>
            </div>
          </div>

          <div className="flex gap-6">
            <div className="flex-shrink-0 w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
              3
            </div>
            <div>
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                Get Smart Recommendations
              </h2>
              <p className="text-gray-600">
                Based on your needs, we recommend the best access method - rent, borrow, buy, or hire - with reasoning.
              </p>
            </div>
          </div>

          <div className="flex gap-6">
            <div className="flex-shrink-0 w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
              4
            </div>
            <div>
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                Browse Matching Assets
              </h2>
              <p className="text-gray-600">
                See a ranked list of assets that match your needs, with match scores and availability information.
              </p>
            </div>
          </div>

          <div className="flex gap-6">
            <div className="flex-shrink-0 w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
              5
            </div>
            <div>
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                Book Securely
              </h2>
              <p className="text-gray-600">
                Send offers, confirm bookings, make secure payments, and complete the transaction with OTP-based handover.
              </p>
            </div>
          </div>

          <div className="flex gap-6">
            <div className="flex-shrink-0 w-12 h-12 bg-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
              6
            </div>
            <div>
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                Return & Rate
              </h2>
              <p className="text-gray-600">
                Return the asset, submit condition reports, and rate your experience to build trust in the community.
              </p>
            </div>
          </div>
        </div>

        <div className="mt-12 text-center">
          <Link
            to="/register"
            className="bg-indigo-600 text-white px-8 py-3 rounded-lg text-lg font-semibold hover:bg-indigo-700"
          >
            Get Started Now
          </Link>
        </div>
      </div>
    </div>
  );
}
