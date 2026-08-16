export default function Browse() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Browse Assets</h1>
      
      <div className="bg-white p-12 rounded-lg border border-gray-200 text-center">
        <div className="text-6xl mb-4">🔍</div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">No assets available yet</h2>
        <p className="text-gray-600 mb-6">Be the first to list an asset on NeedX!</p>
        <button className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700">
          List an Asset
        </button>
      </div>
    </div>
  );
}
