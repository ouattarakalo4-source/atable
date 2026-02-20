import { useState } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { createOrder } from '../services/api';

export default function CartPage() {
  const { tableUuid } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [cart, setCart] = useState(location.state?.cart || []);
  const [loading, setLoading] = useState(false);

  const updateQuantity = (itemId, delta) => {
    setCart(cart.map(item => {
      if (item.id === itemId) {
        const newQty = item.quantity + delta;
        return newQty > 0 ? { ...item, quantity: newQty } : null;
      }
      return item;
    }).filter(Boolean));
  };

  const total = cart.reduce((sum, item) =>
    sum + parseFloat(item.price) * item.quantity, 0
  );

  const handleOrder = async () => {
    setLoading(true);
    try {
      const items = cart.map(item => ({
        menu_item_id: item.id,
        quantity: item.quantity,
        preferences: null,
      }));

      const result = await createOrder(tableUuid, items);
      navigate(`/order/${result.order_id}`, { state: { tableUuid } });
    } catch (error) {
      alert('Erreur lors de la commande');
    } finally {
      setLoading(false);
    }
  };

  if (cart.length === 0) {
    return (
      <div className='min-h-screen bg-gray-50 p-8 text-center'>
        <p className='text-gray-600'>Votre panier est vide</p>
        <button
          onClick={() => navigate(`/menu/${tableUuid}`)}
          className='mt-4 text-blue-600'
        >
          Retour au menu
        </button>
      </div>
    );
  }

  return (
    <div className='min-h-screen bg-gray-50'>
      <div className='bg-blue-600 text-white p-6'>
        <h1 className='text-2xl font-bold'>🛒 Votre panier</h1>
      </div>

      <div className='p-4'>
        {cart.map(item => (
          <div key={item.id} className='bg-white p-4 mb-2 rounded-lg shadow-sm'>
            <div className='flex justify-between items-center'>
              <div>
                <h3 className='font-semibold'>{item.name}</h3>
                <p className='text-sm text-gray-600'>{item.price}€</p>
              </div>
              <div className='flex items-center gap-3'>
                <button
                  onClick={() => updateQuantity(item.id, -1)}
                  className='w-8 h-8 bg-gray-200 rounded'
                >
                  -
                </button>
                <span className='font-semibold'>{item.quantity}</span>
                <button
                  onClick={() => updateQuantity(item.id, 1)}
                  className='w-8 h-8 bg-gray-200 rounded'
                >
                  +
                </button>
              </div>
            </div>
          </div>
        ))}

        <div className='mt-6 bg-white p-6 rounded-lg shadow-sm'>
          <div className='flex justify-between text-xl font-bold'>
            <span>Total</span>
            <span>{total.toFixed(2)}€</span>
          </div>
          <button
            onClick={handleOrder}
            disabled={loading}
            className='w-full mt-4 bg-green-600 text-white py-4 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50'
          >
            {loading ? 'Envoi...' : 'Commander'}
          </button>
        </div>
      </div>
    </div>
  );
}
