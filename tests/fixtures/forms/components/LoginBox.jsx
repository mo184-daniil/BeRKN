export function LoginBox({ submit }) {
  return (
    <div id="formLogin">
      <input type="email" name="email" placeholder="Почта" />
      <input type="password" name="password" placeholder="Пароль" />
      <button onClick={submit}>Войти</button>
    </div>
  );
}
