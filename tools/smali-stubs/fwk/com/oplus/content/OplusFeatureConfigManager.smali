.class public Lcom/oplus/content/OplusFeatureConfigManager;
.super Ljava/lang/Object;
.source "OplusFeatureConfigManager.java"

# "No ColorOS feature", as LineageOS's oplus-fwk answers. crDroid's own copy reports the linear motor
# vibrator, whose system service only ColorOS has.


# static fields
.field private static final sInstance:Lcom/oplus/content/OplusFeatureConfigManager;


# direct methods
.method static constructor <clinit>()V
    .registers 1

    new-instance v0, Lcom/oplus/content/OplusFeatureConfigManager;

    invoke-direct {v0}, Lcom/oplus/content/OplusFeatureConfigManager;-><init>()V

    sput-object v0, Lcom/oplus/content/OplusFeatureConfigManager;->sInstance:Lcom/oplus/content/OplusFeatureConfigManager;

    return-void
.end method

.method private constructor <init>()V
    .registers 1

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static getInstance()Lcom/oplus/content/OplusFeatureConfigManager;
    .registers 1

    sget-object v0, Lcom/oplus/content/OplusFeatureConfigManager;->sInstance:Lcom/oplus/content/OplusFeatureConfigManager;

    return-object v0
.end method


# virtual methods
.method public hasFeature(Ljava/lang/String;)Z
    .registers 2

    const/4 p1, 0x0

    return p1
.end method
