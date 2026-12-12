import React from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { ArrowLeft } from 'lucide-react-native';

type PolicyName = 'privacy' | 'cookies';

const policies = {
  privacy: {
    title: 'Política de privacidad',
    subtitle: 'Tratamiento de datos personales · Colombia',
    sections: [
      {
        title: 'Responsable y contacto',
        body: 'El responsable del tratamiento es el administrador de la aplicación Cabaña, quien actúa como persona natural y no como sociedad. Para consultas, solicitudes o reclamos: cristhopercamargo89@gmail.com.',
      },
      {
        title: 'Datos y finalidades',
        body: 'Podemos tratar nombre, correo, teléfono, usuario y rol; datos de autenticación y seguridad; pedidos, productos, mesas, movimientos, pagos y solicitudes de soporte; y registros técnicos necesarios para operar y proteger el servicio. Se utilizan para administrar cuentas, autenticar usuarios, gestionar las operaciones, prestar soporte, mantener la seguridad y cumplir obligaciones legales.',
      },
      {
        title: 'Fundamento y proveedores',
        body: 'Cuando la ley lo requiera, solicitaremos autorización previa, expresa e informada. No vendemos datos personales. Proveedores de alojamiento, correo, almacenamiento de imágenes o infraestructura podrán acceder a los datos estrictamente necesarios para prestar el servicio, bajo medidas de protección apropiadas. También podremos comunicar información por obligación legal o requerimiento válido de autoridad.',
      },
      {
        title: 'Conservación y seguridad',
        body: 'Conservamos los datos durante el tiempo necesario para las finalidades informadas y los plazos legales, contables o de defensa de derechos aplicables. Aplicamos controles técnicos y organizativos razonables; ningún medio puede garantizar seguridad absoluta.',
      },
      {
        title: 'Tus derechos',
        body: 'Puedes solicitar conocer, actualizar o rectificar tus datos; pedir prueba de autorización cuando corresponda; conocer su uso; presentar consultas o reclamos; y solicitar revocatoria o supresión cuando legalmente proceda. Escribe a cristhopercamargo89@gmail.com indicando tu nombre, un medio de respuesta y la solicitud. Podremos solicitar información razonable para verificar tu identidad y responderemos en los términos legales aplicables. También puedes acudir a la Superintendencia de Industria y Comercio una vez agotado el trámite ante el responsable.',
      },
      {
        title: 'Actualizaciones',
        body: 'La política puede cambiar para reflejar modificaciones del servicio o de la normativa. La versión vigente se publicará en la aplicación con su fecha de actualización.',
      },
    ],
    note: 'El responsable debe confirmar que los datos, proveedores, plazos de conservación y canales descritos coinciden con la operación real antes de publicar el servicio.',
  },
  cookies: {
    title: 'Política de cookies',
    subtitle: 'Cookies y almacenamiento local',
    sections: [
      {
        title: 'Tecnologías utilizadas',
        body: 'La versión web utiliza almacenamiento local del navegador para conservar el token de sesión y almacenamiento de sesión para reutilizar ciertos elementos de navegación. La aplicación móvil utiliza almacenamiento del dispositivo para conservar la sesión y datos necesarios para funciones como el carrito de la carta. Estos mecanismos no son cookies, aunque cumplen funciones técnicas similares.',
      },
      {
        title: 'Cookies esenciales y medición',
        body: 'La aplicación no incorpora intencionalmente cookies propias de publicidad, perfilamiento o analítica. La sesión se administra mediante los mecanismos de almacenamiento local descritos arriba. El navegador, el sistema operativo o los proveedores técnicos podrían utilizar cookies o identificadores propios para prestar o proteger sus servicios.',
      },
      {
        title: 'Proveedores externos',
        body: 'Algunas pantallas web pueden cargar recursos externos, como tipografías o iconos. Esos proveedores pueden recibir información técnica de la solicitud y aplicar sus propias políticas. Los proveedores y sus tecnologías pueden variar según la versión y configuración del despliegue.',
      },
      {
        title: 'Cómo administrar el almacenamiento',
        body: 'Puedes borrar o bloquear cookies desde la configuración del navegador, y borrar el almacenamiento local o de sesión del sitio. Esto puede cerrar tu sesión o eliminar preferencias y datos temporales. En dispositivos móviles, puedes cerrar sesión o borrar los datos de la aplicación desde los ajustes del sistema. Bloquear tecnologías esenciales puede impedir el inicio de sesión o algunas funciones.',
      },
      {
        title: 'Cambios y contacto',
        body: 'Si se incorporan cookies no esenciales o tecnologías nuevas, actualizaremos esta política y habilitaremos los avisos y controles de consentimiento necesarios cuando corresponda. Para consultas: cristhopercamargo89@gmail.com.',
      },
    ],
    note: 'Antes de publicar, verifica los recursos y servicios de terceros del dominio desplegado. Actualiza esta política si agregas analítica, publicidad, mapas, pagos u otras tecnologías de seguimiento.',
  },
} satisfies Record<PolicyName, {
  title: string;
  subtitle: string;
  sections: { title: string; body: string }[];
  note: string;
}>;

export default function LegalPolicyScreen({ policy }: { policy: PolicyName }) {
  const router = useRouter();
  const content = policies[policy];

  return (
    <SafeAreaView style={styles.container} edges={['top', 'left', 'right']}>
      <View style={styles.header}>
        <Pressable onPress={() => router.canGoBack() ? router.back() : router.replace('/')} style={styles.backButton}>
          <ArrowLeft size={20} color="#F0B35A" />
          <Text style={styles.backText}>Volver</Text>
        </Pressable>
        <View style={styles.policyLinks}>
          <Pressable onPress={() => router.replace('/politica-privacidad' as any)}>
            <Text style={[styles.link, policy === 'privacy' && styles.activeLink]}>Privacidad</Text>
          </Pressable>
          <Pressable onPress={() => router.replace('/politica-cookies' as any)}>
            <Text style={[styles.link, policy === 'cookies' && styles.activeLink]}>Cookies</Text>
          </Pressable>
        </View>
      </View>
      <ScrollView contentContainerStyle={styles.content}>
        <Text style={styles.eyebrow}>{content.subtitle}</Text>
        <Text style={styles.title}>{content.title}</Text>
        <Text style={styles.updated}>Última actualización: 12 de diciembre de 2026</Text>
        {content.sections.map((section) => (
          <View key={section.title} style={styles.section}>
            <Text style={styles.sectionTitle}>{section.title}</Text>
            <Text style={styles.body}>{section.body}</Text>
          </View>
        ))}
        <Text style={styles.note}>{content.note}</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#1D1A17' },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 18, paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: '#45382E' },
  backButton: { flexDirection: 'row', alignItems: 'center', gap: 7, minHeight: 40 },
  backText: { color: '#F0B35A', fontWeight: '700' },
  policyLinks: { flexDirection: 'row', gap: 16 },
  link: { color: '#B8A99A', paddingVertical: 8 },
  activeLink: { color: '#F0B35A', fontWeight: '800' },
  content: { width: '100%', maxWidth: 850, alignSelf: 'center', padding: 22, paddingBottom: 48 },
  eyebrow: { color: '#F0B35A', fontSize: 12, letterSpacing: 1.1, fontWeight: '700' },
  title: { color: '#F5EBDD', fontSize: 30, lineHeight: 37, fontWeight: '800', marginTop: 8 },
  updated: { color: '#998C80', fontSize: 12, marginTop: 10 },
  section: { marginTop: 23 },
  sectionTitle: { color: '#F0B35A', fontSize: 17, fontWeight: '700', marginBottom: 7 },
  body: { color: '#C9B9A9', fontSize: 14, lineHeight: 22 },
  note: { color: '#C9B9A9', fontSize: 12, lineHeight: 18, marginTop: 28, padding: 14, borderLeftWidth: 3, borderLeftColor: '#F0B35A', backgroundColor: '#29231E' },
});
