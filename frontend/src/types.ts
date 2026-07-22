export interface Party {
  name: string;
  inn: string;
  kpp: string;
  ogrn: string;
  address: string;
  bank_name: string;
  bank_bik: string;
  bank_account: string;
  corr_account: string;
  signatory: string;
  signatory_title: string;
  phone: string;
  email: string;
}

export interface LineItem {
  name: string;
  quantity: string;
  unit: string;
  price: string;
}

export interface TemplateInfo {
  id: string;
  title: string;
  description: string;
}

export interface GenerateRequest {
  documents: string[];
  buyer: Party;
  seller: Party | null;
  deal: {
    number: string;
    date: string | null;
    subject: string;
    items: LineItem[];
    payment_days: number;
  };
}

export interface DocumentInfo {
  doc_type: string;
  title: string;
  filename: string;
  size: number;
  download_url: string;
}

export interface GenerateResponse {
  package_id: string;
  documents: DocumentInfo[];
  zip_url: string;
  total: string;
  total_in_words: string;
}

export function emptyParty(): Party {
  return {
    name: "",
    inn: "",
    kpp: "",
    ogrn: "",
    address: "",
    bank_name: "",
    bank_bik: "",
    bank_account: "",
    corr_account: "",
    signatory: "",
    signatory_title: "Директор",
    phone: "",
    email: "",
  };
}
