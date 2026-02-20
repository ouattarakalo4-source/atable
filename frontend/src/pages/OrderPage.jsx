import { useEffect, useState } from 'react';
import { useParams, useLocation } from 'react-router-dom';

export default function OrderPage() {
  const { orderId } = useParams();
  const location = useLocation();
  const tableUuid = location.state?.tableUuid;
  const [status, setStatus] = useState('pending');

  useEffect(() => {
    if (!tableUuid) return;

    // Connexion WebSocket
    const ws = new WebSocket(`ws://localhost:8000/ws/table/${tableUuid}`);

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'order_status_changed' && data.order_id === orderId) {
        setStatus(data.status);
      }
    };

    return () => ws.close();
  }, [tableUuid, orderId]);

  const statusConfig = {
    pending: { text: 'Commande reçue', color: 'bg-blue-100 text-blue-800', icon: '📝' },
    preparing: { text: 'En préparation', color: 'bg-yellow-100 text-yellow-800', icon: '👨‍🍳' },
    ready: { text: 'Prête !', color: 'bg-green-100 text-green-800', icon: '✅' },
    served: { text: 'Servie', color: 'bg-gray-100 text-gray-800', icon: '🍽' },
  };

  const config = statusConfig[status];

  return (
    <div className='min-h-screen bg-gray-50'>
      <div className='bg-blue-600 text-white p-6'>
        <h1 className='text-2xl font-bold'>Suivi de commande</h1>
        <p className='text-sm opacity-90'>#{orderId.slice(0, 8)}</p>
      </div>

      <div className='p-8 text-center'>
        <div className={`inline-block p-8 rounded-full ${config.color} text-6xl mb-4`}>
          {config.icon}
        </div>
        <h2 className='text-2xl font-bold text-gray-800'>{config.text}</h2>
        <p className='text-gray-600 mt-2'>Nous vous préviendrons dès que votre commande sera prête</p>
      </div>
    </div>
  );
}
