import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('renders main EmotiGift title', () => {
  render(<App />);
  const titleElement = screen.getByRole('heading', { level: 1, name: /🎁 EmotiGift/i });
  expect(titleElement).toBeInTheDocument();
});

test('renders input field for Reddit username', () => {
  render(<App />);
  const inputElement = screen.getByPlaceholderText(/例: spez/i);
  expect(inputElement).toBeInTheDocument();
});

test('renders submit button', () => {
  render(<App />);
  const buttonElement = screen.getByText(/プレゼントを提案する/i);
  expect(buttonElement).toBeInTheDocument();
});
