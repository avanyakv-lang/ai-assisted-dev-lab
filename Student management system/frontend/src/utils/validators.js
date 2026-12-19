export function validateEmail(value) {
  if (!value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) || value.length > 120) return 'Enter a valid email address'
  return ''
}
export function validatePassword(value) {
  if (!value || value.length < 8 || !/[A-Za-z]/.test(value) || !/\d/.test(value)) return 'Password must be 8+ characters with a letter and a number'
  return ''
}
export function validateName(value) {
  if (!value || value.length > 50 || !/^[A-Za-zÀ-ÖØ-öø-ÿ .'-]+$/.test(value)) return 'Enter a valid name'
  return ''
}
export function validateRoll(value) {
  if (!/^[A-Z0-9]{6,15}$/.test(value || '')) return 'Roll number must be 6-15 characters (A-Z, 0-9)'
  return ''
}
export function validateAge(dob) {
  if (!dob) return 'Date of birth must give an age between 16 and 60'
  const birth = new Date(`${dob}T00:00:00`)
  if (Number.isNaN(birth.getTime())) return 'Date of birth must give an age between 16 and 60'
  const now = new Date()
  let age = now.getFullYear() - birth.getFullYear()
  if (now < new Date(now.getFullYear(), birth.getMonth(), birth.getDate())) age--
  if (age < 16 || age > 60) return 'Date of birth must give an age between 16 and 60'
  return ''
}
