from flask import Flask, render_template, request
import stripe
from dotenv import load_dotenv
import os
import json

load_dotenv()

stripe_secret_key = os.getenv("secret_key")
stripe_publishable_key = os.getenv("publishable_key")
stripe_webhook_secret = os.getenv("webhook_secret")

stripe.api_key = stripe_secret_key

print("Secret:", stripe_secret_key)
print("Publishable:", stripe_publishable_key)


app = Flask(__name__)
@app.route('/')
def index():
    return render_template('index.html',
                            publishable_key=stripe_publishable_key
                            )

# Route to handle the payment form submission
@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    try:
        # Create a new Stripe Checkout Session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'EPD Display',
                    },
                    'unit_amount': 5000,  # Amount in cents ($50.00)
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url='http://localhost:5000/success',
            cancel_url='http://localhost:5000/cancel',
        )
        return {'id': session.id}
    except Exception as e:
        return str(e), 400
    
@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/cancel')
def cancel():
    return render_template('cancel.html')

@app.route('/webhook', methods=['POST'])
def webhook():

    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')

    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            stripe_webhook_secret
        )

    except ValueError:
        return 'Invalid payload', 400

    except stripe.error.SignatureVerificationError:
        return 'Invalid signature', 400

    print(event['type'])

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        print('Payment was successful!')
        print(session['id'])

    return '', 200


if __name__ == '__main__':
    app.run(debug=True)