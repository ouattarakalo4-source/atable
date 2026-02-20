import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MenuPage from './pages/MenuPage';
import CartPage from './pages/CartPage';
import OrderPage from './pages/OrderPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path='/menu/:tableUuid' element={<MenuPage />} />
        <Route path='/cart/:tableUuid' element={<CartPage />} />
        <Route path='/order/:orderId' element={<OrderPage />} />
        <Route path='/' element={<Navigate to='/menu/test-uuid' replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
