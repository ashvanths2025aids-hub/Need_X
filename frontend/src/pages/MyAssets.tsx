import { Link } from 'react-router-dom';

export default function MyAssets() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">My Assets</h1>
        <Link
          to="/create-asset"
          className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700"
        >
          List New Asset
        </Link>
      </div>
      
      <div className="bg-white p-12 rounded-lg border border-gray-200 text-center">
        <div className="text-6xl mb-4">📦</div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">No assets listed yet</h2>
        <p className="text-gray-600 mb-6">Start listing your assets to share with the community</p>
        <Link
          to="/create-asset"
          className="inline-block bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700"
        >
          List Your First Asset
        </Link>
      </div>
    </div>
  );
}
