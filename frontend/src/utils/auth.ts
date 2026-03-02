const TOKEN_KEY = "token";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function isAuthenticated() {
  // Проверяем только наличие токена, не валидность.
  // Истёкший токен вернёт 401 от API → интерцептор очистит его и редиректнет на /login.
  return getToken() !== null;
}
