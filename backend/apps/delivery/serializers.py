from rest_framework import serializers
from .models import Delivery, DeliveryTracking, DeliveryProof, DeliverySLA


class DeliveryTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryTracking
        fields = ('id', 'delivery', 'latitude', 'longitude', 'accuracy', 'speed', 'heading', 'recorded_at')
        read_only_fields = ('id', 'delivery', 'recorded_at')


class DeliveryProofSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryProof
        fields = ('id', 'delivery', 'photo', 'signature', 'notes', 'created_at')
        read_only_fields = ('id', 'delivery', 'created_at')


class DeliverySerializer(serializers.ModelSerializer):
    tracking = DeliveryTrackingSerializer(many=True, read_only=True)
    proofs = DeliveryProofSerializer(many=True, read_only=True)

    class Meta:
        model = Delivery
        fields = ('id', 'order', 'rider', 'status', 'pickup_instructions', 'dropoff_instructions',
                  'pickup_location', 'dropoff_location', 'distance_km', 'estimated_duration_minutes',
                  'earned_amount', 'tip_amount', 'payment_status', 'assigned_at', 'accepted_at',
                  'picked_up_at', 'arrived_at', 'delivered_at', 'tracking', 'proofs', 'metadata',
                  'created_at', 'updated_at')