// Test Backend Connection
console.log('🔍 Testing Backend Connection...\n');

async function testBackend() {
  console.log('1️⃣ Testing /api/health endpoint...');
  try {
    const response = await fetch('http://127.0.0.1:5000/api/health');
    console.log('✅ Status:', response.status);
    const data = await response.json();
    console.log('✅ Response:', data);
  } catch (err) {
    console.error('❌ Failed:', err.message);
  }

  console.log('\n2️⃣ Testing /api/health via proxy (as if in browser)...');
  try {
    const response = await fetch('/api/health');
    console.log('✅ Status:', response.status);
    const data = await response.json();
    console.log('✅ Response:', data);
  } catch (err) {
    console.error('❌ Failed:', err.message);
  }

  console.log('\n3️⃣ Testing Crop Recommendation API...');
  try {
    const response = await fetch('/api/crop-recommendation', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        soil: 'Loamy',
        season: 'Kharif',
        state: 'Maharashtra',
        acreage: 1.0
      })
    });
    console.log('✅ Status:', response.status);
    const data = await response.json();
    console.log('✅ Response:', data);
  } catch (err) {
    console.error('❌ Failed:', err.message);
  }
}

testBackend();
