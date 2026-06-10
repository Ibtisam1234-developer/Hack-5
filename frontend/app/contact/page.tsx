import SupportForm from '@/components/SupportForm';

export default function ContactPage() {
  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <h1 className="text-3xl font-bold text-center mb-8">Customer Support</h1>
      <SupportForm apiEndpoint="http://localhost:8000/support/submit" />
    </div>
  );
}
