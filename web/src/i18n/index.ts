import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import en from './en/translation.json';
import kh from './kh/translation.json';

i18n.use(initReactI18next).init({
    resources: {
        en: { translation: en },
        kh: { translation: kh }
    },

    lng: 'en',
    fallbackLng: 'en',
    interpolation: { escapeValue: false }
});

function setDocumentFont(lng: string) {
    const font = lng === 'kh'
        ? '"Kantumruy Pro", sans-serif'
        : '"Helvetica Neue", Arial, sans-serif';
    document.documentElement.style.setProperty('--app-font', font);
}

i18n.on('languageChanged', (lng) => {
    document.documentElement.lang = lng;
    setDocumentFont(lng);
});

if (typeof document !== 'undefined') {
    document.documentElement.lang = i18n.language;
    setDocumentFont(i18n.language);
}

export default i18n;

