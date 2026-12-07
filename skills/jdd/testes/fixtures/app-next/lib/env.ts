export const opcoesCookie = (maxAge: number) => ({ httpOnly: true, sameSite: 'lax', path: '/', maxAge });
