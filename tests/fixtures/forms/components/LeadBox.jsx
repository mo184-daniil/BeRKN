export function LeadBox({ send }) {
  return (
    <div className="lead-box">
      <input type="tel" name="phone" placeholder="Телефон" />
      <button onClick={send}>Оставить заявку</button>
    </div>
  );
}
