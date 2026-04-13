"""Synthetic tests for on_bind_field hook regression.

These tests verify that the on_bind_field hook receives fields that have
already been bound to their parent schema, so field.parent, field.name,
and field.root are accessible during the hook.
"""

from marshmallow import Schema, fields


class TestOnBindFieldParentAccess:
    """Verify that on_bind_field provides access to the field's parent schema."""

    def test_field_parent_is_set_during_on_bind_field(self):
        """The field's parent should be the schema instance when on_bind_field runs."""
        parents_seen = {}

        class MySchema(Schema):
            name = fields.Str()
            age = fields.Int()

            def on_bind_field(self, field_name, field_obj):
                parents_seen[field_name] = field_obj.parent

        schema = MySchema()
        for field_name in ("name", "age"):
            assert parents_seen[field_name] is schema, (
                f"Expected field '{field_name}' parent to be the schema instance, "
                f"got {parents_seen[field_name]!r}"
            )

    def test_field_name_is_set_during_on_bind_field(self):
        """The field's name attribute should be populated when on_bind_field runs."""
        names_seen = {}

        class MySchema(Schema):
            email = fields.Str()

            def on_bind_field(self, field_name, field_obj):
                names_seen[field_name] = field_obj.name

        MySchema()
        assert names_seen["email"] == "email"

    def test_field_root_is_set_during_on_bind_field(self):
        """The field's root attribute should reference the schema when on_bind_field runs."""
        roots_seen = {}

        class MySchema(Schema):
            value = fields.Float()

            def on_bind_field(self, field_name, field_obj):
                roots_seen[field_name] = field_obj.root

        schema = MySchema()
        assert roots_seen["value"] is schema

    def test_on_bind_field_can_use_parent_to_customize_field(self):
        """on_bind_field should be able to use the parent schema to make decisions."""

        class TaggingSchema(Schema):
            title = fields.Str()
            count = fields.Int()

            def on_bind_field(self, field_name, field_obj):
                # A realistic use case: add schema-class info to field metadata
                assert field_obj.parent is not None
                field_obj.metadata = {
                    **field_obj.metadata,
                    "schema_class": field_obj.parent.__class__.__name__,
                }

        schema = TaggingSchema()
        assert schema.fields["title"].metadata["schema_class"] == "TaggingSchema"
        assert schema.fields["count"].metadata["schema_class"] == "TaggingSchema"

    def test_nested_schema_on_bind_field_parent(self):
        """In nested schemas, on_bind_field should reference the nested schema as parent."""
        inner_parents = {}

        class InnerSchema(Schema):
            bar = fields.Str()

            def on_bind_field(self, field_name, field_obj):
                inner_parents[field_name] = field_obj.parent

        class OuterSchema(Schema):
            nested = fields.Nested(InnerSchema)

        schema = OuterSchema()
        nested_schema = schema.fields["nested"].schema
        assert inner_parents["bar"] is nested_schema
