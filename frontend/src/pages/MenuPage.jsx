import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getMenu } from '../services/api';

export default function MenuPage() {
  const { tableUuid } = useParams();
  const navigate = useNavigate();
  const [menu, setMenu] = useState([]);
  const [cart, setCart] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadMenu();
  }, []);

  const loadMenu = async () => {
    try {
      const data = await getMenu();
      setMenu(data);
    } catch (error) {
      alert('Erreur de chargement du menu');
    } finally {
      setLoading(false);
    }
  };

  const addToCart = (item) => {
    const existing = cart.find(c => c.id === item.id);
    if (existing) {
      setCart(cart.map(c =>
        c.id === item.id ? { ...c, quantity: c.quantity + 1 } : c
      ));
    } else {
      setCart([...cart, { ...item, quantity: 1 }]);
    }
  };

  const groupedMenu = menu.reduce((acc, item) => {
    if (!acc[item.category]) acc[item.category] = [];
    acc[item.category].push(item);
    return acc;
  }, {});

  const categoryNames = {
    starter: 'Entrées',
    main: 'Plats',
    dessert: 'Desserts',
    drink: 'Boissons',
  };

  if (loading) return <div className='p-8'>Chargement...</div>;

  return (
    <div className='min-h-screen bg-gray-50'>
      {/* Header */}
      <div className='bg-blue-600 text-white p-6'>
        <h1 className='text-2xl font-bold'>🍽 À Table</h1>
        <p className='text-sm opacity-90 mt-1'>Menu du jour</p>
      </div>

      {/* Menu */}
      <div className='p-4'>
        {Object.keys(groupedMenu).map(category => (
          <div key={category} className='mb-6'>
            <h2 className='text-xl font-bold text-gray-800 mb-3'>
              {categoryNames[category]}
            </h2>
            <div className='space-y-2'>
              {groupedMenu[category].map(item => (
                <div
                  key={item.id}
                  className='bg-white p-4 rounded-lg shadow-sm border'
                >
                  <div className='flex justify-between items-start'>
                    <div className='flex-1'>
                      <h3 className='font-semibold text-gray-900'>
                        {item.name}
                      </h3>
                      <p className='text-sm text-gray-600 mt-1'>
                        {item.description}
                      </p>
                      {item.allergens?.length > 0 && (
                        <p className='text-xs text-red-600 mt-1'>
                          Allergènes : {item.allergens.join(', ')}
                        </p>
                      )}
                    </div>
                    <div className='ml-4 text-right'>
                      <p className='font-bold text-lg text-blue-600'>
                        {item.price}€
                      </p>
                      <button
                        onClick={() => addToCart(item)}
                        className='mt-2 bg-blue-600 text-white px-4 py-1 rounded-lg text-sm hover:bg-blue-700'
                      >
                        Ajouter
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Panier flottant */}
      {cart.length > 0 && (
        <div className='fixed bottom-0 left-0 right-0 bg-white border-t shadow-lg p-4'>
          <div className='flex justify-between items-center'>
            <div>
              <p className='font-semibold'>{cart.length} article(s)</p>
              <p className='text-sm text-gray-600'>
                Total : {cart.reduce((sum, item) =>
                  sum + parseFloat(item.price) * item.quantity, 0
                ).toFixed(2)}€
              </p>
            </div>
            <button
              onClick={() => navigate(`/cart/${tableUuid}`, { state: { cart } })}
              className='bg-green-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-700'
            >
              Voir le panier
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
