import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/button';
import { Card, CardContent } from '../components/ui/card';
import { Shirt, Layers, Baby, Package, LogOut, Home } from 'lucide-react';
import './OwnerDashboardPage.css';

export const OwnerDashboardPage = () => {
  const navigate = useNavigate();
  const { isAuthenticated, loading, logout } = useAuth();

  useEffect(() => {
    if (!loading && !isAuthenticated) {
      navigate('/login');
    }
  }, [isAuthenticated, loading, navigate]);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  if (loading) {
    return <div className="loading-screen">Loading...</div>;
  }

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="owner-dashboard">
      <header className="dashboard-header">
        <div className="header-content">
          <h1 className="dashboard-title">Owner Dashboard</h1>
          <p className="dashboard-subtitle">Milan Readymades Management</p>
        </div>
        <div className="header-actions">
          <Button variant="outline" onClick={() => navigate('/')} data-testid="view-website-btn">
            <Home size={18} />
            View Website
          </Button>
          <Button variant="destructive" onClick={handleLogout} data-testid="logout-btn">
            <LogOut size={18} />
            Logout
          </Button>
        </div>
      </header>

      <div className="dashboard-content">
        <section className="section-intro">
          <h2>Select a Section to Manage</h2>
          <p>Choose a category below to view and manage products</p>
        </section>

        <div className="sections-grid">
          <Card 
            className="section-card" 
            onClick={() => navigate('/owner/section/men')}
            data-testid="men-section-card"
          >
            <CardContent className="section-card-content">
              <div className="section-icon">
                <Shirt size={64} strokeWidth={1.5} />
              </div>
              <h3>Men's Section</h3>
              <p>Manage men's traditional and contemporary wear</p>
              <Button variant="ghost" className="manage-btn">
                Manage Products →
              </Button>
            </CardContent>
          </Card>

          <Card 
            className="section-card" 
            onClick={() => navigate('/owner/section/women')}
            data-testid="women-section-card"
          >
            <CardContent className="section-card-content">
              <div className="section-icon">
                <Layers size={64} strokeWidth={1.5} />
              </div>
              <h3>Women's Section</h3>
              <p>Manage sarees, ethnic and western wear</p>
              <Button variant="ghost" className="manage-btn">
                Manage Products →
              </Button>
            </CardContent>
          </Card>

          <Card 
            className="section-card" 
            onClick={() => navigate('/owner/section/kids')}
            data-testid="kids-section-card"
          >
            <CardContent className="section-card-content">
              <div className="section-icon">
                <Baby size={64} strokeWidth={1.5} />
              </div>
              <h3>Kids Section</h3>
              <p>Manage kids traditional, casual and party wear</p>
              <Button variant="ghost" className="manage-btn">
                Manage Products →
              </Button>
            </CardContent>
          </Card>

          <Card 
            className="section-card" 
            onClick={() => navigate('/owner/section/accessories')}
            data-testid="accessories-section-card"
          >
            <CardContent className="section-card-content">
              <div className="section-icon">
                <Package size={64} strokeWidth={1.5} />
              </div>
              <h3>Accessories Section</h3>
              <p>Manage belts, socks, towels and more</p>
              <Button variant="ghost" className="manage-btn">
                Manage Products →
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
