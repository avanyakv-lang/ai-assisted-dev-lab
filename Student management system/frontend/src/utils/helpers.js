export function getErrorMessage(error) {
  return error?.response?.data?.error?.message
    || error?.response?.data?.message
    || error?.message
    || 'Something went wrong'
}

export function getFieldErrors(error) {
  const details = error?.response?.data?.error?.details
  return details && typeof details === 'object' ? details : {}
}
