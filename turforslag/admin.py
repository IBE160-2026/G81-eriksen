from django.contrib import admin
from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from turforslag import innloggingsgrense
from turforslag.forms import FEIL_FOR_MANGE_FORSOK
from turforslag.models import Bruker, BrukerManager


class GrensetAdminInnlogging(AdminAuthenticationForm):  # NFR-8, AR-9
    """Admin-innloggingen med samme grense for mislykkede forsøk som den vanlige innloggingen.

    Forsøkene telles per e-postadresse i samme tabell, så grensen gjelder uansett hvilken side
    det logges inn på (`/logg-inn/` eller `/admin/login/`).
    """

    def clean(self):
        epost = BrukerManager.normalize_email(self.cleaned_data.get("username"))
        na = timezone.now()
        if epost:
            innloggingsgrense.rydd_gamle(na)
            if innloggingsgrense.er_epost_sperret(epost, na):
                raise ValidationError(FEIL_FOR_MANGE_FORSOK, code="for_mange_forsok")
        try:
            data = super().clean()
        except ValidationError:
            if epost:
                innloggingsgrense.lagre_forsok(epost, na)
            raise
        if epost:
            innloggingsgrense.slett_forsok(epost)
        return data


admin.site.login_form = GrensetAdminInnlogging


class BrukerOpprettSkjema(AdminUserCreationForm):
    class Meta:
        model = Bruker
        fields = ("email",)


class BrukerEndreSkjema(UserChangeForm):
    class Meta:
        model = Bruker
        fields = "__all__"


@admin.register(Bruker)
class BrukerAdmin(UserAdmin):
    """Admin for `Bruker` uten brukernavn, fornavn og etternavn (AR-9)."""

    form = BrukerEndreSkjema
    add_form = BrukerOpprettSkjema
    ordering = ("email",)
    list_display = ("email", "is_staff", "is_active", "brukt_heving")
    search_fields = ("email",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Tilganger",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Nivå", {"fields": ("brukt_heving",)}),
        ("Datoer", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "usable_password", "password1", "password2"),
            },
        ),
    )
