import app
client = app.app.test_client()
response = client.post('/predict', json={'message': 'Free prize'})
print(response.status_code)
print(response.get_data(as_text=True))
