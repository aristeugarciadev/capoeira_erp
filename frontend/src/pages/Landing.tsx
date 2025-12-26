import React from 'react';
import { Link } from 'react-router-dom';

const Landing = () => {
  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div
        className="h-screen bg-cover bg-center flex flex-col justify-center items-center"
        style={{ backgroundImage: "url('https://source.unsplash.com/random/1600x900/?capoeira')" }}
      >
        <div className="bg-black bg-opacity-50 p-10 rounded-lg text-center">
          <h1 className="text-5xl font-bold mb-4">ERP Capoeira</h1>
          <p className="text-xl mb-8">Gerencie sua academia de capoeira de forma fácil e eficiente.</p>
          <div>
            <Link to="/login" className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded mr-4">
              Login
            </Link>
            <Link to="/register" className="bg-green-500 hover:bg-green-700 text-white font-bold py-2 px-4 rounded">
              Cadastre-se
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Landing;
